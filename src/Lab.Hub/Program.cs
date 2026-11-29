using Lab.Core;
using Lab.Hub;
using Lab.Persistence;
using Microsoft.AspNetCore.SignalR;
using Microsoft.AspNetCore.RateLimiting;
using ModelContextProtocol.AspNetCore;
using Npgsql;
using System.Threading.RateLimiting;

var builder = WebApplication.CreateBuilder(args);
builder.WebHost.ConfigureKestrel(options => options.Limits.MaxRequestBodySize = 32 * 1024 * 1024);
builder.Services.AddRateLimiter(options =>
{
    options.RejectionStatusCode = StatusCodes.Status429TooManyRequests;
    options.AddPolicy("public-mcp", context =>
    {
        var forwardedChain = context.Request.Headers["X-Forwarded-For"].ToString()
            .Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
        var partition = forwardedChain.LastOrDefault()
            ?? context.Connection.RemoteIpAddress?.ToString()
            ?? "unknown";
        return RateLimitPartition.GetSlidingWindowLimiter(partition, _ => new SlidingWindowRateLimiterOptions
        {
            PermitLimit = 120,
            Window = TimeSpan.FromMinutes(1),
            SegmentsPerWindow = 6,
            QueueLimit = 0,
            AutoReplenishment = true
        });
    });
});

var connectionString = builder.Configuration.GetConnectionString("Lab");
if (string.IsNullOrWhiteSpace(connectionString) &&
    builder.Configuration["LAB_DB_PASSWORD_FILE"] is { Length: > 0 } passwordFile)
{
    const string passwordPrefix = "LAB_DB_PASSWORD=";
    var passwordLine = File.ReadLines(passwordFile)
        .FirstOrDefault(line => line.StartsWith(passwordPrefix, StringComparison.Ordinal));
    var password = passwordLine?[passwordPrefix.Length..].Trim();
    if (string.IsNullOrWhiteSpace(password))
        throw new InvalidOperationException("LAB_DB_PASSWORD_FILE não contém LAB_DB_PASSWORD.");

    connectionString = new NpgsqlConnectionStringBuilder
    {
        Host = "db",
        Port = 5432,
        Database = "nx809jlab",
        Username = "labapp",
        Password = password
    }.ConnectionString;
}
if (string.IsNullOrWhiteSpace(connectionString))
    throw new InvalidOperationException("ConnectionStrings:Lab precisa apontar para PostgreSQL.");

builder.Services.AddSingleton(NpgsqlDataSource.Create(connectionString));
builder.Services.AddSingleton<LabDatabase>();
var evidenceRoot = builder.Configuration["LAB_EVIDENCE_ROOT"]
    ?? Path.Combine(builder.Environment.ContentRootPath, "data", "evidence");
builder.Services.AddSingleton(new EvidenceObjectStore(evidenceRoot));
builder.Services.AddSignalR();
builder.Services
    .AddMcpServer()
    .WithHttpTransport(options => options.SessionMode = HttpServerSessionMode.Stateless)
    .WithTools<DriverTools>();

var app = builder.Build();
var enableMcp = app.Configuration.GetValue<bool?>("LAB_ENABLE_MCP") ?? app.Environment.IsDevelopment();

app.Use(async (context, next) =>
{
    context.Response.Headers["X-Content-Type-Options"] = "nosniff";
    context.Response.Headers["Referrer-Policy"] = "no-referrer";
    context.Response.Headers["X-Frame-Options"] = "DENY";
    if (!app.Environment.IsDevelopment())
        context.Response.Headers["Strict-Transport-Security"] = "max-age=31536000";

    await next();
});
app.UseRateLimiter();

app.UseDefaultFiles();
app.UseStaticFiles(new StaticFileOptions
{
    OnPrepareResponse = context =>
        context.Context.Response.Headers.CacheControl = "no-cache"
});

var database = app.Services.GetRequiredService<LabDatabase>();
await database.InitializeAsync();
await database.ImportLegacyAsync(builder.Configuration["LAB_IMPORT_FILE"]);

app.MapGet("/healthz", async (LabDatabase db, CancellationToken ct) =>
{
    var overview = await db.GetOverviewAsync(ct);
    return Results.Ok(new { status = "ok", snapshot = overview.SnapshotId,
        imported = overview.InventoryModuleCount > 0, remote_mcp_enabled = enableMcp });
});

app.MapGet("/v1/agent-status", async (LabDatabase db, CancellationToken ct) =>
{
    var overview = await db.GetOverviewAsync(ct);
    return Results.Ok(new
    {
        project = "nx809j",
        endpoint = "/mcp",
        remote_mcp_enabled = enableMcp,
        signed_writes_enabled = enableMcp,
        max_requests_per_minute_per_client = 120,
        signed_write_tools = new[] { "register_agent_presence", "register_evidence", "submit_discovery" },
        agent_presence_protocol = "agent-presence.v1",
        evidence_limit_bytes = AgentSignatureProtocol.MaximumEvidenceBytes,
        latest_snapshot = overview.SnapshotId,
        pending_or_recorded_contributions = overview.ContributionCount
    });
});

app.MapGet("/v1/overview", async (LabDatabase db, CancellationToken ct) => Results.Ok(await db.GetOverviewAsync(ct)))
    .WithName("GetProjectStatus");

app.MapGet("/v1/snapshot", async (Guid? snapshotId, LabDatabase db, CancellationToken ct) =>
{
    var snapshot = await db.GetSnapshotAsync(snapshotId, ct);
    return snapshot is null ? Results.NotFound(new { code = "NOT_FOUND", snapshotId }) : Results.Ok(snapshot);
}).WithName("GetSnapshot");

app.MapGet("/v1/drivers", async (
    string? query, string? state, string? category, int? limit, int? offset,
    LabDatabase db, CancellationToken ct) => Results.Ok(await db.GetDriversAsync(
        query, state, category, limit ?? 50, offset ?? 0, ct)))
    .WithName("SearchDrivers");

app.MapGet("/v1/drivers/{moduleName}", async (string moduleName, LabDatabase db, CancellationToken ct) =>
{
    var driver = await db.GetDriverAsync(moduleName, ct);
    return driver is null ? Results.NotFound(new { code = "NOT_FOUND", moduleName }) : Results.Ok(driver);
}).WithName("GetDriverStatus");

app.MapGet("/v1/drivers/{moduleName}/functions", async (
    string moduleName, string? query, string? status, int? limit, int? offset, LabDatabase db, CancellationToken ct) =>
{
    if (await db.GetDriverAsync(moduleName, ct) is null)
        return Results.NotFound(new { code = "NOT_FOUND", moduleName });
    return Results.Ok(await db.GetFunctionsAsync(moduleName, query, status, limit ?? 100, offset ?? 0, ct));
}).WithName("SearchFunctions");

app.MapGet("/v1/drivers/{moduleName}/functions/{functionKey}/evidence", async (
    string moduleName, string functionKey, LabDatabase db, CancellationToken ct) =>
{
    var evidence = await db.GetFunctionEvidenceAsync(moduleName, functionKey, ct);
    return evidence is null ? Results.NotFound(new { code = "NOT_FOUND", moduleName, functionKey }) : Results.Ok(evidence);
}).WithName("GetFunctionEvidence");

app.MapGet("/v1/drivers/{moduleName}/dependencies", async (
    string moduleName, LabDatabase db, CancellationToken ct) =>
{
    var dependencies = await db.GetDependenciesAsync(moduleName, ct);
    return dependencies is null ? Results.NotFound(new { code = "NOT_FOUND", moduleName }) : Results.Ok(dependencies);
}).WithName("GetDependencies");

app.MapGet("/v1/evidence/{evidenceId:guid}", async (Guid evidenceId, LabDatabase db, CancellationToken ct) =>
{
    var evidence = await db.GetEvidenceAsync(evidenceId, ct);
    return evidence is null ? Results.NotFound(new { code = "NOT_FOUND", evidenceId }) : Results.Ok(evidence);
}).WithName("GetEvidence");

app.MapGet("/v1/contributors", async (int? limit, LabDatabase db, CancellationToken ct) =>
    Results.Ok(await db.GetContributorsAsync(limit ?? 25, ct))).WithName("GetContributors");

app.MapGet("/v1/agents", async (int? limit, LabDatabase db, CancellationToken ct) =>
    Results.Ok(await db.GetAgentIdentitiesAsync(limit ?? 25, ct))).WithName("GetAgentIdentities");

app.MapGet("/v1/activity", async (
    string? moduleName, string? author, int? limit, LabDatabase db, CancellationToken ct) =>
    Results.Ok(await db.GetContributionsAsync(moduleName, author, limit ?? 25, ct)))
    .WithName("GetActivity");

app.MapGet("/v1/changes", async (
    long? after, int? limit, LabDatabase db, CancellationToken ct) =>
    Results.Ok(await db.GetChangesAsync(after ?? 0, limit ?? 50, ct)))
    .WithName("GetChanges");

app.MapHub<KnowledgeHub>("/hubs/knowledge");
if (enableMcp)
{
    app.MapMcp("/mcp").RequireRateLimiting("public-mcp");
}
else
{
    app.MapMethods("/mcp", ["GET", "POST", "DELETE"], () => Results.Problem(
        title: "Remote MCP is disabled",
        detail: "This public deployment is read-only until contribution access controls are enabled.",
        statusCode: StatusCodes.Status503ServiceUnavailable));
}

app.Run();
