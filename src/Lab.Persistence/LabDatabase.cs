using System.Data;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Lab.Core;
using Microsoft.Extensions.Logging;
using Npgsql;
using NpgsqlTypes;

namespace Lab.Persistence;

public sealed class LabDatabase(NpgsqlDataSource dataSource, ILogger<LabDatabase> logger)
{
    public static readonly Guid ProjectId = ProjectIdentity.Id;
    private static readonly JsonSerializerOptions JsonOptions = new() { PropertyNameCaseInsensitive = true };

    public async Task InitializeAsync(CancellationToken cancellationToken = default)
    {
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        foreach (var migration in new[]
                 {
                     "001_initial.sql",
                     "002_discovery_contract.sql",
                     "003_official_kernel_target.sql",
                     "004_discovery_revisions.sql",
                     "005_signed_evidence.sql",
                     "006_agent_mcp_access.sql",
                     "007_agent_presence.sql"
                 })
        {
            await using var stream = typeof(LabDatabase).Assembly.GetManifestResourceStream($"Lab.Persistence.Migrations.{migration}")
                ?? throw new InvalidOperationException($"A migration {migration} não foi incorporada no assembly.");
            using var reader = new StreamReader(stream, Encoding.UTF8);
            var sql = await reader.ReadToEndAsync(cancellationToken);
            await using var command = new NpgsqlCommand(sql, connection);
            await command.ExecuteNonQueryAsync(cancellationToken);
        }
    }

    public async Task<bool> ImportLegacyAsync(string? importPath, CancellationToken cancellationToken = default)
    {
        if (string.IsNullOrWhiteSpace(importPath) || !File.Exists(importPath))
            return false;

        var payload = await File.ReadAllTextAsync(importPath, Encoding.UTF8, cancellationToken);
        var document = JsonSerializer.Deserialize<LegacyImportDocument>(payload, JsonOptions)
            ?? throw new InvalidDataException("O arquivo de importação legado está vazio ou inválido.");

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var transaction = await connection.BeginTransactionAsync(IsolationLevel.ReadCommitted, cancellationToken);

        var kernelTarget = document.KernelTarget;
        const string snapshotSql = """
            INSERT INTO import_snapshots (
                snapshot_id, source_repo, source_head, source_worktree_clean, dirty_item_count,
                source_manifest_sha256, imported_at, inventory_module_count, mapped_driver_count,
                mapped_function_count, source_status, kernel_version, kernel_source_root,
                kernel_source_status, kernel_source_manifest_sha256, kernel_manifest_file_count,
                kernel_board_file_count)
            VALUES (
                @snapshot_id, @source_repo, @source_head, @source_worktree_clean, @dirty_item_count,
                @source_manifest_sha256, @imported_at, @inventory_module_count, @mapped_driver_count,
                @mapped_function_count, @source_status, @kernel_version, @kernel_source_root,
                @kernel_source_status, @kernel_source_manifest_sha256, @kernel_manifest_file_count,
                @kernel_board_file_count)
            ON CONFLICT (snapshot_id) DO NOTHING;
            """;

        await using (var command = new NpgsqlCommand(snapshotSql, connection, transaction))
        {
            command.Parameters.AddWithValue("snapshot_id", document.SnapshotId);
            command.Parameters.AddWithValue("source_repo", document.SourceRepo);
            command.Parameters.AddWithValue("source_head", document.SourceHead);
            command.Parameters.AddWithValue("source_worktree_clean", document.SourceWorktreeClean);
            command.Parameters.AddWithValue("dirty_item_count", document.DirtyItemCount);
            command.Parameters.AddWithValue("source_manifest_sha256", document.SourceManifestSha256);
            command.Parameters.AddWithValue("imported_at", document.ImportedAt);
            command.Parameters.AddWithValue("inventory_module_count", document.InventoryModuleCount);
            command.Parameters.AddWithValue("mapped_driver_count", document.MappedDriverCount);
            command.Parameters.AddWithValue("mapped_function_count", document.MappedFunctionCount);
            command.Parameters.AddWithValue("source_status", document.SourceWorktreeClean ? "CLEAN_SNAPSHOT" : "UNRECONCILED_LOCAL_WORKTREE");
            command.Parameters.AddWithValue("kernel_version", kernelTarget?.Version ?? "unknown");
            command.Parameters.AddWithValue("kernel_source_root", kernelTarget?.SourceRoot ?? "not supplied");
            command.Parameters.AddWithValue("kernel_source_status", kernelTarget?.SourceStatus ?? "NOT_CAPTURED");
            command.Parameters.AddWithValue("kernel_source_manifest_sha256",
                (object?)kernelTarget?.SourceManifestSha256 ?? DBNull.Value);
            command.Parameters.AddWithValue("kernel_manifest_file_count", kernelTarget?.ManifestFileCount ?? 0);
            command.Parameters.AddWithValue("kernel_board_file_count", kernelTarget?.BoardFileCount ?? 0);
            if (await command.ExecuteNonQueryAsync(cancellationToken) == 0)
            {
                await transaction.RollbackAsync(cancellationToken);
                logger.LogInformation("Snapshot legado {SnapshotId} já foi importado; sem alterações.", document.SnapshotId);
                return false;
            }
        }

        await using (var command = new NpgsqlCommand(DriverInsertSql, connection, transaction))
        {
            command.Parameters.AddWithValue("snapshot_id", document.SnapshotId);
            command.Parameters.Add(new NpgsqlParameter("payload", NpgsqlDbType.Jsonb) { Value = payload });
            await command.ExecuteNonQueryAsync(cancellationToken);
        }

        await using (var command = new NpgsqlCommand(FunctionInsertSql, connection, transaction))
        {
            command.Parameters.AddWithValue("snapshot_id", document.SnapshotId);
            command.Parameters.Add(new NpgsqlParameter("payload", NpgsqlDbType.Jsonb) { Value = payload });
            await command.ExecuteNonQueryAsync(cancellationToken);
        }

        await transaction.CommitAsync(cancellationToken);
        logger.LogInformation("Importado snapshot {SnapshotId}: {Modules} módulos de inventário e {Mapped} mapas de driver.",
            document.SnapshotId, document.InventoryModuleCount, document.MappedDriverCount);
        return true;
    }

    public async Task<DashboardOverview> GetOverviewAsync(CancellationToken cancellationToken = default)
    {
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        const string snapshotSql = """
            SELECT snapshot_id, source_head, source_worktree_clean, dirty_item_count, imported_at,
                   inventory_module_count, mapped_driver_count, source_status,
                   kernel_version, kernel_source_root, kernel_source_status, kernel_source_manifest_sha256,
                   kernel_manifest_file_count, kernel_board_file_count
            FROM import_snapshots
            ORDER BY imported_at DESC, snapshot_id DESC
            LIMIT 1;
            """;
        await using var command = new NpgsqlCommand(snapshotSql, connection);
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        if (!await reader.ReadAsync(cancellationToken))
        {
            await reader.DisposeAsync();
            return new DashboardOverview(null, "unknown", null, 0, null, 0, 0, 0, 0, 0, 0, 0,
                await CountContributorsAsync(connection, cancellationToken),
                await CountContributionsAsync(connection, cancellationToken), "NO_IMPORT",
                "unknown", "not supplied", "NOT_CAPTURED", null, 0, 0);
        }

        var snapshot = reader.GetGuid(0);
        var sourceHead = reader.GetString(1);
        var worktreeClean = reader.GetBoolean(2);
        var dirtyCount = reader.GetInt32(3);
        var importedAt = reader.GetFieldValue<DateTimeOffset>(4);
        var moduleCount = reader.GetInt32(5);
        var mapCount = reader.GetInt32(6);
        var sourceStatus = reader.GetString(7);
        var kernelVersion = reader.GetString(8);
        var kernelSourceRoot = reader.GetString(9);
        var kernelSourceStatus = reader.GetString(10);
        var kernelSourceManifestSha256 = NullableString(reader, 11)?.Trim();
        var kernelManifestFileCount = reader.GetInt32(12);
        var kernelBoardFileCount = reader.GetInt32(13);
        await reader.DisposeAsync();

        const string summarySql = """
            SELECT
                COALESCE(SUM(function_count), 0)::int,
                COALESCE(SUM(offline_exact_count), 0)::int,
                COALESCE(SUM(deviation_count), 0)::int,
                COALESCE(SUM(review_count), 0)::int,
                COUNT(*) FILTER (WHERE hardware_validation IN ('PASS', 'HARDWARE_VALIDATED'))::int
            FROM driver_inventory
            WHERE snapshot_id = @snapshot_id;
            """;
        await using var summary = new NpgsqlCommand(summarySql, connection);
        summary.Parameters.AddWithValue("snapshot_id", snapshot);
        await using var row = await summary.ExecuteReaderAsync(cancellationToken);
        await row.ReadAsync(cancellationToken);
        var mappedFunctions = row.GetInt32(0);
        var offlineExactCount = row.GetInt32(1);
        var deviationCount = row.GetInt32(2);
        var reviewCount = row.GetInt32(3);
        var hardwareValidatedCount = row.GetInt32(4);
        await row.DisposeAsync();

        return new DashboardOverview(
            snapshot, sourceHead, worktreeClean, dirtyCount, importedAt, moduleCount, mapCount,
            mappedFunctions, offlineExactCount, deviationCount, reviewCount, hardwareValidatedCount,
            await CountContributorsAsync(connection, cancellationToken),
            await CountContributionsAsync(connection, cancellationToken), sourceStatus,
            kernelVersion, kernelSourceRoot, kernelSourceStatus, kernelSourceManifestSha256,
            kernelManifestFileCount, kernelBoardFileCount);
    }

    public async Task<SnapshotSummary?> GetSnapshotAsync(Guid? snapshotId = null, CancellationToken cancellationToken = default)
    {
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        const string sql = """
            SELECT snapshot_id, source_repo, source_head, source_worktree_clean, dirty_item_count,
                   source_manifest_sha256, imported_at, inventory_module_count, mapped_driver_count,
                   mapped_function_count, source_status, kernel_version, kernel_source_root,
                   kernel_source_status, kernel_source_manifest_sha256, kernel_manifest_file_count,
                   kernel_board_file_count
            FROM import_snapshots
            WHERE (@snapshot_id IS NULL OR snapshot_id = @snapshot_id)
            ORDER BY imported_at DESC, snapshot_id DESC
            LIMIT 1;
            """;
        await using var command = new NpgsqlCommand(sql, connection);
        command.Parameters.Add(new NpgsqlParameter("snapshot_id", NpgsqlDbType.Uuid)
        {
            Value = (object?)snapshotId ?? DBNull.Value
        });
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        return await reader.ReadAsync(cancellationToken)
            ? new SnapshotSummary(
                reader.GetGuid(0), reader.GetString(1), reader.GetString(2), reader.GetBoolean(3),
                reader.GetInt32(4), reader.GetString(5).Trim(), reader.GetFieldValue<DateTimeOffset>(6),
                reader.GetInt32(7), reader.GetInt32(8), reader.GetInt32(9), reader.GetString(10),
                reader.GetString(11), reader.GetString(12), reader.GetString(13),
                NullableString(reader, 14)?.Trim(), reader.GetInt32(15), reader.GetInt32(16))
            : null;
    }

    public async Task<FunctionMapEntry?> GetFunctionEvidenceAsync(
        string moduleName, string functionKey, CancellationToken cancellationToken = default)
    {
        const string sql = """
            WITH latest AS (
                SELECT snapshot_id FROM import_snapshots
                ORDER BY imported_at DESC, snapshot_id DESC LIMIT 1
            )
            SELECT f.subject_id, f.function_key, f.stock_function, f.source_file, f.source_function, f.stock_entry,
                   f.status, f.semantic_equivalence, f.independent_review, f.attestation, f.evidence::text
            FROM function_maps f JOIN latest l USING (snapshot_id)
            WHERE f.module_name = @module_name AND f.function_key = @function_key;
            """;
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var command = new NpgsqlCommand(sql, connection);
        command.Parameters.AddWithValue("module_name", moduleName.Trim());
        command.Parameters.AddWithValue("function_key", functionKey.Trim());
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        return await reader.ReadAsync(cancellationToken)
            ? new FunctionMapEntry(
                reader.GetGuid(0), reader.GetString(1), NullableString(reader, 2), NullableString(reader, 3),
                NullableString(reader, 4), NullableString(reader, 5), reader.GetString(6), NullableString(reader, 7),
                NullableString(reader, 8), NullableString(reader, 9), JsonSerializer.Deserialize<string[]>(reader.GetString(10)) ?? [])
            : null;
    }

    public async Task<DependencyReport?> GetDependenciesAsync(string moduleName, CancellationToken cancellationToken = default)
    {
        var driver = await GetDriverAsync(moduleName, cancellationToken);
        return driver is null ? null : new DependencyReport(
            driver.ModuleName,
            "NOT_CAPTURED",
            "The imported reconstruction maps do not contain a canonical dependency relation. No dependencies were inferred.",
            []);
    }

    public async Task<EvidenceRecord?> GetEvidenceAsync(Guid evidenceId, CancellationToken cancellationToken = default)
    {
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        const string sql = """
            SELECT e.evidence_id, e.artifact_sha256, e.sha256, e.object_key, e.tool_name, e.tool_version,
                   e.run_id, e.author_id, e.display_name, e.observed_at, e.created_at,
                   COALESCE((SELECT seq FROM change_events c
                             WHERE c.project_id = e.project_id AND c.ref_id = e.evidence_id
                               AND c.event_type = 'evidence.registered'), 0),
                   e.signature_algorithm, e.signing_public_key, e.signature,
                   e.signed_payload_sha256, e.signed_payload
            FROM evidence_records e
            WHERE e.project_id = @project_id AND e.evidence_id = @evidence_id;
            """;
        await using var command = new NpgsqlCommand(sql, connection);
        command.Parameters.AddWithValue("project_id", ProjectId);
        command.Parameters.AddWithValue("evidence_id", evidenceId);
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        return await reader.ReadAsync(cancellationToken)
            ? new EvidenceRecord(reader.GetGuid(0), reader.GetString(1).Trim(), reader.GetString(2).Trim(),
                reader.GetString(3), reader.GetString(4), reader.GetString(5), reader.GetGuid(6),
                reader.GetString(7), reader.GetString(8),
                reader.IsDBNull(9) ? null : reader.GetFieldValue<DateTimeOffset>(9),
                reader.GetFieldValue<DateTimeOffset>(10), reader.GetInt64(11), false,
                ReadSignatureProof(reader, 12))
            : null;
    }

    public async Task<bool> HasKnownArtifactAsync(string artifactSha256, CancellationToken cancellationToken = default)
    {
        const string sql = """
            SELECT EXISTS (
                SELECT 1 FROM driver_inventory d
                WHERE d.snapshot_id = (
                    SELECT snapshot_id FROM import_snapshots
                    ORDER BY imported_at DESC, snapshot_id DESC LIMIT 1)
                  AND (BTRIM(d.stock_sha256) = @sha256
                       OR BTRIM(d.candidate_sha256) = @sha256
                       OR BTRIM(d.sha256) = @sha256));
            """;
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var command = new NpgsqlCommand(sql, connection);
        command.Parameters.AddWithValue("sha256", artifactSha256);
        return await command.ExecuteScalarAsync(cancellationToken) is true;
    }

    public async Task<IReadOnlyList<DriverCard>> GetDriversAsync(
        string? query, string? state, string? category, int limit, int offset,
        CancellationToken cancellationToken = default)
    {
        const string sql = """
            WITH latest AS (
                SELECT snapshot_id FROM import_snapshots
                ORDER BY imported_at DESC, snapshot_id DESC LIMIT 1
            )
            SELECT d.module_name, d.display_name, d.category, d.path, d.sha256, d.size_bytes,
                   d.has_reconstruction_map, d.reconstruction_state, d.hardware_validation,
                   d.independent_review, d.semantic_equivalence, d.function_count,
                   d.offline_exact_count, d.deviation_count, d.review_count, d.stock_sha256,
                   d.candidate_sha256, d.map_sha256, d.source_updated_at, d.needs_reconciliation
            FROM driver_inventory d JOIN latest l USING (snapshot_id)
            WHERE (@query IS NULL OR d.module_name ILIKE '%' || @query || '%' OR d.display_name ILIKE '%' || @query || '%')
              AND (@state IS NULL OR d.reconstruction_state = @state)
              AND (@category IS NULL OR d.category = @category)
            ORDER BY d.has_reconstruction_map DESC, d.category, d.module_name
            LIMIT @limit OFFSET @offset;
            """;

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var command = new NpgsqlCommand(sql, connection);
        AddNullableText(command, "query", query);
        AddNullableText(command, "state", state);
        AddNullableText(command, "category", category);
        command.Parameters.AddWithValue("limit", Math.Clamp(limit, 1, 100));
        command.Parameters.AddWithValue("offset", Math.Max(offset, 0));
        return await ReadDriverCardsAsync(command, cancellationToken);
    }

    public async Task<DriverCard?> GetDriverAsync(string moduleName, CancellationToken cancellationToken = default)
    {
        const string sql = """
            WITH latest AS (
                SELECT snapshot_id FROM import_snapshots
                ORDER BY imported_at DESC, snapshot_id DESC LIMIT 1
            )
            SELECT d.module_name, d.display_name, d.category, d.path, d.sha256, d.size_bytes,
                   d.has_reconstruction_map, d.reconstruction_state, d.hardware_validation,
                   d.independent_review, d.semantic_equivalence, d.function_count,
                   d.offline_exact_count, d.deviation_count, d.review_count, d.stock_sha256,
                   d.candidate_sha256, d.map_sha256, d.source_updated_at, d.needs_reconciliation
            FROM driver_inventory d JOIN latest l USING (snapshot_id)
            WHERE d.module_name = @module_name;
            """;

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var command = new NpgsqlCommand(sql, connection);
        command.Parameters.AddWithValue("module_name", moduleName.Trim());
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        return await reader.ReadAsync(cancellationToken) ? ReadDriverCard(reader) : null;
    }

    public async Task<IReadOnlyList<FunctionMapEntry>> GetFunctionsAsync(
        string moduleName, string? query, string? status, int limit, int offset,
        CancellationToken cancellationToken = default)
    {
        const string sql = """
            WITH latest AS (
                SELECT snapshot_id FROM import_snapshots
                ORDER BY imported_at DESC, snapshot_id DESC LIMIT 1
            )
            SELECT f.subject_id, f.function_key, f.stock_function, f.source_file, f.source_function, f.stock_entry,
                   f.status, f.semantic_equivalence, f.independent_review, f.attestation, f.evidence::text
            FROM function_maps f JOIN latest l USING (snapshot_id)
            WHERE f.module_name = @module_name
              AND (@query IS NULL OR f.function_key ILIKE '%' || @query || '%' OR f.stock_function ILIKE '%' || @query || '%' OR f.source_function ILIKE '%' || @query || '%')
              AND (@status IS NULL OR f.status = @status)
            ORDER BY f.stock_entry NULLS LAST, f.function_key
            LIMIT @limit OFFSET @offset;
            """;

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var command = new NpgsqlCommand(sql, connection);
        command.Parameters.AddWithValue("module_name", moduleName.Trim());
        AddNullableText(command, "query", query);
        AddNullableText(command, "status", status);
        command.Parameters.AddWithValue("limit", Math.Clamp(limit, 1, 200));
        command.Parameters.AddWithValue("offset", Math.Clamp(offset, 0, 100_000));
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        var results = new List<FunctionMapEntry>();
        while (await reader.ReadAsync(cancellationToken))
        {
            results.Add(new FunctionMapEntry(
                reader.GetGuid(0), reader.GetString(1), NullableString(reader, 2), NullableString(reader, 3),
                NullableString(reader, 4), NullableString(reader, 5), reader.GetString(6), NullableString(reader, 7),
                NullableString(reader, 8), NullableString(reader, 9), JsonSerializer.Deserialize<string[]>(reader.GetString(10)) ?? []));
        }
        return results;
    }

    public async Task<IReadOnlyList<ContributorSummary>> GetContributorsAsync(int limit, CancellationToken cancellationToken = default)
    {
        const string sql = """
            SELECT author_id, display_name, COUNT(*)::int,
                   COUNT(*) FILTER (WHERE review_status = 'pending_review')::int,
                   COUNT(*) FILTER (WHERE review_status <> 'pending_review')::int,
                   MAX(received_at)
            FROM contributions
            GROUP BY author_id, display_name
            ORDER BY COUNT(*) DESC, MAX(received_at) DESC
            LIMIT @limit;
            """;
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var command = new NpgsqlCommand(sql, connection);
        command.Parameters.AddWithValue("limit", Math.Clamp(limit, 1, 100));
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        var results = new List<ContributorSummary>();
        while (await reader.ReadAsync(cancellationToken))
            results.Add(new ContributorSummary(reader.GetString(0), reader.GetString(1), reader.GetInt32(2),
                reader.GetInt32(3), reader.GetInt32(4), reader.GetFieldValue<DateTimeOffset>(5)));
        return results;
    }

    public async Task<IReadOnlyList<AgentIdentitySummary>> GetAgentIdentitiesAsync(
        int limit, CancellationToken cancellationToken = default)
    {
        const string sql = """
            WITH latest_presence AS (
                SELECT DISTINCT ON (fingerprint)
                       fingerprint, client_name, client_version, created_at
                FROM agent_presence_events
                WHERE project_id = @project_id
                  AND created_at > now() - interval '90 days'
                ORDER BY fingerprint, created_at DESC, session_id DESC
            ), contribution_counts AS (
                SELECT author_id,
                       COUNT(*)::int AS contribution_count,
                       COUNT(*) FILTER (WHERE review_status = 'pending_review')::int AS pending_count,
                       COUNT(*) FILTER (WHERE review_status <> 'pending_review')::int AS reviewed_count
                FROM contributions
                WHERE project_id = @project_id
                GROUP BY author_id
            )
            SELECT 'key:' || p.fingerprint,
                   'agent-' || left(p.fingerprint, 12),
                   p.client_name,
                   p.client_version,
                   p.created_at,
                   COALESCE(c.contribution_count, 0),
                   COALESCE(c.pending_count, 0),
                   COALESCE(c.reviewed_count, 0)
            FROM latest_presence p
            LEFT JOIN contribution_counts c ON c.author_id = 'key:' || p.fingerprint
            ORDER BY p.created_at DESC, p.fingerprint
            LIMIT @limit;
            """;
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var command = new NpgsqlCommand(sql, connection);
        command.Parameters.AddWithValue("project_id", ProjectId);
        command.Parameters.AddWithValue("limit", Math.Clamp(limit, 1, 100));
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        var results = new List<AgentIdentitySummary>();
        while (await reader.ReadAsync(cancellationToken))
        {
            var contributionCount = reader.GetInt32(5);
            results.Add(new AgentIdentitySummary(
                reader.GetString(0), reader.GetString(1), reader.GetString(2), reader.GetString(3),
                reader.GetFieldValue<DateTimeOffset>(4), contributionCount > 0,
                contributionCount, reader.GetInt32(6), reader.GetInt32(7)));
        }
        return results;
    }

    public async Task<AgentPresenceReceipt> RecordAgentPresenceAsync(
        AgentPresencePayload input,
        VerifiedAgent agent,
        CancellationToken cancellationToken = default)
    {
        AgentPresenceRules.Validate(input);
        EnsureAuthor(agent.AuthorId, agent.DisplayName);

        byte[] publicKeyBytes;
        try
        {
            publicKeyBytes = Convert.FromBase64String(agent.Proof.PublicKeySpkiBase64);
        }
        catch (FormatException exception)
        {
            throw new DomainValidationException($"A chave pública verificada está inválida: {exception.Message}");
        }

        var fingerprint = Convert.ToHexStringLower(SHA256.HashData(publicKeyBytes));
        if (!string.Equals(agent.AuthorId, $"key:{fingerprint}", StringComparison.Ordinal))
            throw new UnauthorizedAccessException("A identidade calculada não corresponde ao fingerprint da chave assinante.");

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var transaction = await connection.BeginTransactionAsync(IsolationLevel.ReadCommitted, cancellationToken);
        await LockProjectAsync(connection, transaction, cancellationToken);

        string? lastKeyEvent = null;
        string? registeredPublicKey = null;
        const string keySql = """
            SELECT event_type, public_key_spki
            FROM agent_key_events
            WHERE project_id = @project_id AND fingerprint = @fingerprint
            ORDER BY created_at DESC, event_id DESC
            LIMIT 1;
            """;
        await using (var command = new NpgsqlCommand(keySql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("fingerprint", fingerprint);
            await using var reader = await command.ExecuteReaderAsync(cancellationToken);
            if (await reader.ReadAsync(cancellationToken))
            {
                lastKeyEvent = reader.GetString(0);
                registeredPublicKey = reader.GetString(1);
            }
        }

        if (registeredPublicKey is not null &&
            !string.Equals(registeredPublicKey, agent.Proof.PublicKeySpkiBase64, StringComparison.Ordinal))
            throw new UnauthorizedAccessException("O fingerprint já está associado a outra chave pública.");
        if (lastKeyEvent == "revoked")
            throw new UnauthorizedAccessException("A chave assinante foi revogada e não pode registrar presença.");

        const string insertSql = """
            INSERT INTO agent_presence_events (
                project_id, session_id, fingerprint, public_key_spki, client_name,
                client_version, request_sha256, signed_payload, signature)
            SELECT @project_id, @session_id, @fingerprint, @public_key_spki, @client_name,
                   @client_version, @request_sha256, @signed_payload, @signature
            WHERE NOT EXISTS (
                SELECT 1 FROM agent_presence_events
                WHERE project_id = @project_id AND fingerprint = @fingerprint
                  AND created_at > now() - interval '5 minutes'
            )
            ON CONFLICT (project_id, session_id) DO NOTHING
            RETURNING created_at;
            """;
        DateTimeOffset? recordedAt;
        await using (var command = new NpgsqlCommand(insertSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("session_id", input.SessionId);
            command.Parameters.AddWithValue("fingerprint", fingerprint);
            command.Parameters.AddWithValue("public_key_spki", agent.Proof.PublicKeySpkiBase64);
            command.Parameters.AddWithValue("client_name", input.ClientName);
            command.Parameters.AddWithValue("client_version", input.ClientVersion);
            command.Parameters.AddWithValue("request_sha256", agent.Proof.SignedPayloadSha256);
            command.Parameters.AddWithValue("signed_payload", agent.Proof.SignedPayloadJson);
            command.Parameters.AddWithValue("signature", agent.Proof.SignatureBase64);
            var value = await command.ExecuteScalarAsync(cancellationToken);
            recordedAt = value switch
            {
                DateTimeOffset dateTimeOffset => dateTimeOffset,
                DateTime dateTime => new DateTimeOffset(DateTime.SpecifyKind(dateTime, DateTimeKind.Utc)),
                _ => null
            };
        }

        var recorded = recordedAt is not null;
        var duplicate = false;
        if (recordedAt is null)
        {
            const string latestSql = """
                SELECT session_id, created_at
                FROM agent_presence_events
                WHERE project_id = @project_id AND fingerprint = @fingerprint
                ORDER BY created_at DESC, session_id DESC
                LIMIT 1;
                """;
            await using var command = new NpgsqlCommand(latestSql, connection, transaction);
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("fingerprint", fingerprint);
            await using var reader = await command.ExecuteReaderAsync(cancellationToken);
            if (await reader.ReadAsync(cancellationToken))
            {
                duplicate = reader.GetGuid(0) == input.SessionId;
                recordedAt = reader.GetFieldValue<DateTimeOffset>(1);
            }
        }

        await transaction.CommitAsync(cancellationToken);
        return new AgentPresenceReceipt(
            agent.AuthorId, agent.DisplayName, recordedAt ?? DateTimeOffset.UtcNow,
            recorded, duplicate);
    }

    public async Task<IReadOnlyList<ContributionActivity>> GetContributionsAsync(
        string? moduleName, string? authorId, int limit, CancellationToken cancellationToken = default)
    {
        const string sql = """
            SELECT c.event_id, c.module_name, c.function_key, c.author_id, c.display_name, c.kind, c.claim,
                   c.review_status, c.trust_level, c.received_at, c.evidence_refs::text,
                   p.discovery_id, p.revision, c.signature_algorithm, c.signing_public_key, c.signature,
                   c.signed_payload_sha256, c.signed_payload
            FROM contributions c
            LEFT JOIN discovery_provenance p
              ON p.project_id = c.project_id AND p.event_id = c.event_id
            WHERE (@module_name IS NULL OR c.module_name = @module_name)
              AND (@author_id IS NULL OR c.author_id ILIKE '%' || @author_id || '%' OR c.display_name ILIKE '%' || @author_id || '%')
            ORDER BY c.received_at DESC
            LIMIT @limit;
            """;
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var command = new NpgsqlCommand(sql, connection);
        AddNullableText(command, "module_name", moduleName);
        AddNullableText(command, "author_id", authorId);
        command.Parameters.AddWithValue("limit", Math.Clamp(limit, 1, 100));
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        var results = new List<ContributionActivity>();
        while (await reader.ReadAsync(cancellationToken))
        {
            results.Add(new ContributionActivity(
                reader.GetGuid(0), reader.GetString(1), NullableString(reader, 2), reader.GetString(3),
                reader.GetString(4), reader.GetString(5), reader.GetString(6), reader.GetString(7),
                reader.GetInt32(8), reader.GetFieldValue<DateTimeOffset>(9),
                JsonSerializer.Deserialize<string[]>(reader.GetString(10)) ?? [], false,
                reader.IsDBNull(11) ? null : reader.GetGuid(11), reader.IsDBNull(12) ? null : reader.GetInt32(12),
                ReadSignatureProof(reader, 13)));
        }
        return results;
    }

    public async Task<IReadOnlyList<ChangeEvent>> GetChangesAsync(long after, int limit, CancellationToken cancellationToken = default)
    {
        const string sql = """
            SELECT seq, event_type, ref_id, revision, created_at
            FROM change_events
            WHERE project_id = @project_id AND seq > @after
            ORDER BY seq
            LIMIT @limit;
            """;
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var command = new NpgsqlCommand(sql, connection);
        command.Parameters.AddWithValue("project_id", ProjectId);
        command.Parameters.AddWithValue("after", Math.Max(after, 0));
        command.Parameters.AddWithValue("limit", Math.Clamp(limit, 1, 100));
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        var changes = new List<ChangeEvent>();
        while (await reader.ReadAsync(cancellationToken))
            changes.Add(new ChangeEvent(reader.GetInt64(0), reader.GetString(1), reader.GetGuid(2),
                reader.IsDBNull(3) ? null : reader.GetInt32(3), reader.GetFieldValue<DateTimeOffset>(4)));
        return changes;
    }

    public async Task<EvidenceRecord> RegisterEvidenceAsync(
        EvidenceInput input, VerifiedAgent agent, int contentBytes, CancellationToken cancellationToken = default)
    {
        EvidenceRules.Validate(input);
        var authorId = agent.AuthorId;
        var displayName = agent.DisplayName;
        EnsureAuthor(authorId, displayName);
        var requestHash = ComputeEvidenceRequestHash(input, authorId);

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var transaction = await connection.BeginTransactionAsync(IsolationLevel.ReadCommitted, cancellationToken);
        await LockProjectAsync(connection, transaction, cancellationToken);

        const string existingSql = """
            SELECT request_hash FROM evidence_records
            WHERE project_id = @project_id AND evidence_id = @evidence_id;
            """;
        await using (var command = new NpgsqlCommand(existingSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("evidence_id", input.EvidenceId);
            var existingHash = await command.ExecuteScalarAsync(cancellationToken) as string;
            if (existingHash is not null)
            {
                if (!string.Equals(existingHash.Trim(), requestHash, StringComparison.Ordinal))
                    throw new IdempotencyConflictException("evidence_id já foi usado com conteúdo ou autoria diferentes.");
                var duplicate = await GetEvidenceAsync(connection, transaction, input.EvidenceId, cancellationToken)
                    ?? throw new InvalidOperationException("O registro de evidência idempotente desapareceu.");
                await transaction.CommitAsync(cancellationToken);
                return duplicate with { Duplicate = true };
            }
        }

        if (!await ReserveSignedWriteAsync(connection, transaction, agent, "register_evidence",
                input.EvidenceId, agent.Proof.SignedPayloadSha256, contentBytes, cancellationToken))
        {
            await transaction.CommitAsync(cancellationToken);
            throw new AgentRateLimitExceededException("A chave atingiu o limite de envios. Aguarde antes de tentar novamente.");
        }

        var snapshotId = await GetLatestSnapshotIdAsync(connection, transaction, cancellationToken)
            ?? throw new DomainNotFoundException("Ainda não há um inventário legado importado.");
        await EnsureArtifactExistsAsync(connection, transaction, snapshotId, input.ArtifactSha256, cancellationToken);

        long sequence;
        const string sequenceSql = "UPDATE projects SET next_seq = next_seq + 1 WHERE id = @project_id RETURNING next_seq;";
        await using (var command = new NpgsqlCommand(sequenceSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            sequence = (long)(await command.ExecuteScalarAsync(cancellationToken)
                ?? throw new InvalidOperationException("Não foi possível alocar a sequência do feed."));
        }

        const string insertSql = """
            INSERT INTO evidence_records (
                project_id, evidence_id, artifact_sha256, sha256, object_key, tool_name, tool_version,
                run_id, observed_at, author_id, display_name, request_hash, signature_algorithm,
                signing_public_key, signature, signed_payload_sha256, signed_payload)
            VALUES (
                @project_id, @evidence_id, @artifact_sha256, @sha256, @object_key, @tool_name, @tool_version,
                @run_id, @observed_at, @author_id, @display_name, @request_hash, @signature_algorithm,
                @signing_public_key, @signature, @signed_payload_sha256, @signed_payload);
            """;
        await using (var command = new NpgsqlCommand(insertSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("evidence_id", input.EvidenceId);
            command.Parameters.AddWithValue("artifact_sha256", input.ArtifactSha256);
            command.Parameters.AddWithValue("sha256", input.Sha256);
            command.Parameters.AddWithValue("object_key", input.ObjectKey);
            command.Parameters.AddWithValue("tool_name", input.Tool.Name.Trim());
            command.Parameters.AddWithValue("tool_version", input.Tool.Version.Trim());
            command.Parameters.AddWithValue("run_id", input.RunId);
            command.Parameters.AddWithValue("observed_at", (object?)input.ObservedAt ?? DBNull.Value);
            command.Parameters.AddWithValue("author_id", authorId);
            command.Parameters.AddWithValue("display_name", displayName);
            command.Parameters.AddWithValue("request_hash", requestHash);
            AddSignatureProof(command, agent.Proof);
            await command.ExecuteNonQueryAsync(cancellationToken);
        }

        await InsertChangeEventAsync(connection, transaction, sequence, "evidence.registered", input.EvidenceId, cancellationToken);
        await transaction.CommitAsync(cancellationToken);

        return await GetEvidenceAsync(input.EvidenceId, cancellationToken)
            ?? throw new InvalidOperationException("O registro de evidência foi gravado mas não pôde ser lido.");
    }

    public async Task<SubmissionResult> SubmitDiscoveryAsync(
        DiscoveryInput input, VerifiedAgent agent, CancellationToken cancellationToken = default)
    {
        DiscoveryRules.Validate(input);
        var authorId = agent.AuthorId;
        var displayName = agent.DisplayName;
        EnsureAuthor(authorId, displayName);
        var claim = input.Claim.Trim();
        var requestHash = ComputeDiscoveryRequestHash(input, claim, authorId);

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var transaction = await connection.BeginTransactionAsync(IsolationLevel.ReadCommitted, cancellationToken);
        await LockProjectAsync(connection, transaction, cancellationToken);

        const string ingestSql = """
            SELECT request_hash, response::text FROM ingest_requests
            WHERE project_id = @project_id AND event_id = @event_id;
            """;
        await using (var command = new NpgsqlCommand(ingestSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("event_id", input.EventId);
            await using var reader = await command.ExecuteReaderAsync(cancellationToken);
            if (await reader.ReadAsync(cancellationToken))
            {
                if (!string.Equals(reader.GetString(0).Trim(), requestHash, StringComparison.Ordinal))
                    throw new IdempotencyConflictException("event_id já foi usado com conteúdo ou autoria diferentes.");
                var prior = JsonSerializer.Deserialize<SubmissionResult>(reader.GetString(1), JsonOptions)
                    ?? throw new InvalidOperationException("A resposta de idempotência salva está inválida.");
                await reader.DisposeAsync();
                await transaction.CommitAsync(cancellationToken);
                return prior with { Duplicate = true };
            }
        }

        const string existingSql = """
            SELECT c.request_hash, c.module_name, c.function_key, c.author_id, c.display_name, c.kind,
                   c.review_status, c.trust_level, c.seq, c.received_at, p.discovery_id, p.revision,
                   c.signature_algorithm, c.signing_public_key, c.signature,
                   c.signed_payload_sha256, c.signed_payload
            FROM contributions c
            LEFT JOIN discovery_provenance p
              ON p.project_id = c.project_id AND p.event_id = c.event_id
            WHERE c.event_id = @event_id;
            """;
        await using (var command = new NpgsqlCommand(existingSql, connection, transaction))
        {
            command.Parameters.AddWithValue("event_id", input.EventId);
            await using var reader = await command.ExecuteReaderAsync(cancellationToken);
            if (await reader.ReadAsync(cancellationToken))
            {
                if (!string.Equals(reader.GetString(0).Trim(), requestHash, StringComparison.Ordinal))
                    throw new IdempotencyConflictException("event_id já foi usado com conteúdo ou autoria diferentes.");
                var prior = new SubmissionResult(input.EventId, reader.GetString(1), NullableString(reader, 2),
                    reader.IsDBNull(10) ? null : reader.GetGuid(10), reader.IsDBNull(11) ? null : reader.GetInt32(11),
                    reader.GetString(3), reader.GetString(4), reader.GetString(5), reader.GetString(6),
                    reader.GetInt32(7), reader.GetInt64(8), true, reader.GetFieldValue<DateTimeOffset>(9),
                    ReadSignatureProof(reader, 12));
                await reader.DisposeAsync();
                await transaction.CommitAsync(cancellationToken);
                return prior;
            }
        }

        if (!await ReserveSignedWriteAsync(connection, transaction, agent, "submit_discovery",
                input.EventId, agent.Proof.SignedPayloadSha256, JsonSerializer.SerializeToUtf8Bytes(input).Length, cancellationToken))
        {
            await transaction.CommitAsync(cancellationToken);
            throw new AgentRateLimitExceededException("A chave atingiu o limite de envios. Aguarde antes de tentar novamente.");
        }

        var snapshotId = await GetLatestSnapshotIdAsync(connection, transaction, cancellationToken)
            ?? throw new DomainNotFoundException("Ainda não há um inventário legado importado.");
        var subject = await ResolveFunctionSubjectAsync(
            connection, transaction, snapshotId, input.Subject.Id, input.ArtifactSha256, cancellationToken);
        await EnsureEvidenceReferencesAsync(
            connection, transaction, input.ArtifactSha256, input.EvidenceRefs, cancellationToken);

        var semanticKey = ComputeSemanticKey(input, claim);
        var discovery = input.Supersedes is Guid priorEvent
            ? await GetDiscoveryForSupersededEventAsync(
                connection, transaction, snapshotId, input.Subject.Id, input.ArtifactSha256,
                input.Predicate, priorEvent, cancellationToken)
            : await GetOrCreateDiscoveryAsync(
                connection, transaction, input.Subject.Id, input.ArtifactSha256, semanticKey, cancellationToken);
        var canonicalHash = ComputeRevisionHash(input, claim);
        var existingRevision = await GetCanonicalRevisionAsync(
            connection, transaction, canonicalHash, cancellationToken);
        int revision;
        if (existingRevision is not null)
        {
            if (existingRevision.DiscoveryId != discovery.Id)
                throw new IdempotencyConflictException("canonical_hash já está associado a outra descoberta.");
            revision = existingRevision.Revision;
        }
        else
        {
            revision = checked(discovery.CurrentRevision + 1);
            // Trust is granted only by an audited review decision; submission kind alone never promotes it.
            const int revisionLevel = 0;
            var valueJson = CanonicalJson(input.Value);
            const string revisionSql = """
                INSERT INTO discovery_revisions (
                    project_id, discovery_id, revision, kind, predicate, claim, value,
                    canonical_hash, author, status, level)
                VALUES (
                    @project_id, @discovery_id, @revision, @kind, @predicate, @claim, @value,
                    @canonical_hash, @author, 'pending_review', @level);
                UPDATE discoveries
                SET current_revision = @revision
                WHERE project_id = @project_id AND id = @discovery_id;
                """;
            await using var command = new NpgsqlCommand(revisionSql, connection, transaction);
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("discovery_id", discovery.Id);
            command.Parameters.AddWithValue("revision", revision);
            command.Parameters.AddWithValue("kind", input.Kind);
            command.Parameters.AddWithValue("predicate", input.Predicate);
            command.Parameters.AddWithValue("claim", claim);
            command.Parameters.Add(new NpgsqlParameter("value", NpgsqlDbType.Jsonb) { Value = valueJson });
            command.Parameters.AddWithValue("canonical_hash", canonicalHash);
            command.Parameters.AddWithValue("author", authorId);
            command.Parameters.AddWithValue("level", revisionLevel);
            await command.ExecuteNonQueryAsync(cancellationToken);
        }

        if (input.EvidenceRefs.Count > 0)
        {
            const string evidenceSql = """
                INSERT INTO revision_evidence (project_id, discovery_id, revision, evidence_id)
                SELECT @project_id, @discovery_id, @revision, evidence.evidence_id
                FROM unnest(@evidence_ids) AS evidence(evidence_id)
                ON CONFLICT DO NOTHING;
                """;
            await using var command = new NpgsqlCommand(evidenceSql, connection, transaction);
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("discovery_id", discovery.Id);
            command.Parameters.AddWithValue("revision", revision);
            command.Parameters.Add(new NpgsqlParameter("evidence_ids", NpgsqlDbType.Array | NpgsqlDbType.Uuid)
            {
                Value = input.EvidenceRefs.ToArray()
            });
            await command.ExecuteNonQueryAsync(cancellationToken);
        }

        long sequence;
        const string sequenceSql = "UPDATE projects SET next_seq = next_seq + 1 WHERE id = @project_id RETURNING next_seq;";
        await using (var command = new NpgsqlCommand(sequenceSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            sequence = (long)(await command.ExecuteScalarAsync(cancellationToken)
                ?? throw new InvalidOperationException("Não foi possível alocar a sequência do feed."));
        }

        const int trustLevel = 0;
        var evidenceJson = JsonSerializer.Serialize(input.EvidenceRefs.Select(id => id.ToString("D")).ToArray());
        var receivedAt = DateTimeOffset.UtcNow;
        const string insertSql = """
            INSERT INTO contributions (
                event_id, project_id, snapshot_id, module_name, function_key, author_id, display_name,
                kind, claim, evidence_refs, artifact_sha256, tool, tool_version, observed_at,
                review_status, trust_level, request_hash, seq, schema_version, subject_kind, subject_id,
                predicate, value, run_id, supersedes, received_at, signature_algorithm,
                signing_public_key, signature, signed_payload_sha256, signed_payload)
            VALUES (
                @event_id, @project_id, @snapshot_id, @module_name, @function_key, @author_id, @display_name,
                @kind, @claim, @evidence_refs, @artifact_sha256, @tool, @tool_version, @observed_at,
                'pending_review', @trust_level, @request_hash, @seq, @schema_version, 'function', @subject_id,
                @predicate, @value, @run_id, @supersedes, @received_at, @signature_algorithm,
                @signing_public_key, @signature, @signed_payload_sha256, @signed_payload);
            """;
        await using (var command = new NpgsqlCommand(insertSql, connection, transaction))
        {
            command.Parameters.AddWithValue("event_id", input.EventId);
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("snapshot_id", snapshotId);
            command.Parameters.AddWithValue("module_name", subject.ModuleName);
            command.Parameters.AddWithValue("function_key", subject.FunctionKey);
            command.Parameters.AddWithValue("author_id", authorId);
            command.Parameters.AddWithValue("display_name", displayName);
            command.Parameters.AddWithValue("kind", input.Kind);
            command.Parameters.AddWithValue("claim", claim);
            command.Parameters.Add(new NpgsqlParameter("evidence_refs", NpgsqlDbType.Jsonb) { Value = evidenceJson });
            command.Parameters.AddWithValue("artifact_sha256", input.ArtifactSha256);
            command.Parameters.AddWithValue("tool", input.Tool.Name.Trim());
            command.Parameters.AddWithValue("tool_version", input.Tool.Version.Trim());
            command.Parameters.AddWithValue("observed_at", (object?)input.ObservedAt ?? DBNull.Value);
            command.Parameters.AddWithValue("trust_level", trustLevel);
            command.Parameters.AddWithValue("request_hash", requestHash);
            command.Parameters.AddWithValue("seq", sequence);
            command.Parameters.Add(new NpgsqlParameter("schema_version", NpgsqlDbType.Smallint) { Value = checked((short)input.SchemaVersion) });
            command.Parameters.AddWithValue("subject_id", input.Subject.Id);
            command.Parameters.AddWithValue("predicate", input.Predicate);
            command.Parameters.Add(new NpgsqlParameter("value", NpgsqlDbType.Jsonb) { Value = CanonicalJson(input.Value) });
            command.Parameters.AddWithValue("run_id", input.RunId);
            command.Parameters.AddWithValue("supersedes", (object?)input.Supersedes ?? DBNull.Value);
            command.Parameters.AddWithValue("received_at", receivedAt);
            AddSignatureProof(command, agent.Proof);
            await command.ExecuteNonQueryAsync(cancellationToken);
        }

        const string provenanceSql = """
            INSERT INTO discovery_provenance (project_id, event_id, discovery_id, revision, principal)
            VALUES (@project_id, @event_id, @discovery_id, @revision, @principal);
            """;
        await using (var command = new NpgsqlCommand(provenanceSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("event_id", input.EventId);
            command.Parameters.AddWithValue("discovery_id", discovery.Id);
            command.Parameters.AddWithValue("revision", revision);
            command.Parameters.AddWithValue("principal", authorId);
            await command.ExecuteNonQueryAsync(cancellationToken);
        }
        if (input.Supersedes is Guid supersededEventId)
        {
            const string supersessionSql = """
                INSERT INTO supersessions (project_id, event_id, superseded_event_id)
                VALUES (@project_id, @event_id, @superseded_event_id);
                """;
            await using var command = new NpgsqlCommand(supersessionSql, connection, transaction);
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("event_id", input.EventId);
            command.Parameters.AddWithValue("superseded_event_id", supersededEventId);
            await command.ExecuteNonQueryAsync(cancellationToken);
        }

        await InsertChangeEventAsync(
            connection, transaction, sequence, "discovery.submitted", input.EventId,
            cancellationToken, revision);

        var result = new SubmissionResult(
            input.EventId, subject.ModuleName, subject.FunctionKey, discovery.Id, revision,
            authorId, displayName, input.Kind, "pending_review", trustLevel, sequence, false, receivedAt,
            agent.Proof);
        const string ingestInsertSql = """
            INSERT INTO ingest_requests (project_id, event_id, request_hash, response, principal)
            VALUES (@project_id, @event_id, @request_hash, @response, @principal);
            """;
        await using (var command = new NpgsqlCommand(ingestInsertSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("event_id", input.EventId);
            command.Parameters.AddWithValue("request_hash", requestHash);
            command.Parameters.Add(new NpgsqlParameter("response", NpgsqlDbType.Jsonb)
            {
                Value = JsonSerializer.Serialize(result)
            });
            command.Parameters.AddWithValue("principal", authorId);
            await command.ExecuteNonQueryAsync(cancellationToken);
        }

        await transaction.CommitAsync(cancellationToken);
        return result;
    }

    public async Task ReserveAgentWriteAsync(
        VerifiedAgent agent,
        string operation,
        Guid requestId,
        string signedPayloadSha256,
        int payloadBytes,
        CancellationToken cancellationToken = default)
    {
        if (operation is not ("register_evidence" or "submit_discovery"))
            throw new DomainValidationException("A operação de escrita do agente não está autorizada.");
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await using var transaction = await connection.BeginTransactionAsync(IsolationLevel.ReadCommitted, cancellationToken);
        await LockProjectAsync(connection, transaction, cancellationToken);
        var allowed = await ReserveSignedWriteAsync(connection, transaction, agent, operation, requestId,
            signedPayloadSha256, payloadBytes, cancellationToken);
        await transaction.CommitAsync(cancellationToken);
        if (!allowed)
            throw new AgentRateLimitExceededException("A chave atingiu o limite de envios. Aguarde antes de tentar novamente.");
    }

    private static async Task<bool> ReserveSignedWriteAsync(
        NpgsqlConnection connection,
        NpgsqlTransaction transaction,
        VerifiedAgent agent,
        string operation,
        Guid requestId,
        string requestSha256,
        int payloadBytes,
        CancellationToken cancellationToken)
    {
        if (payloadBytes is < 0 or > AgentSignatureProtocol.MaximumEvidenceBytes)
            throw new DomainValidationException("O payload submetido excede o limite permitido.");

        byte[] publicKeyBytes;
        try
        {
            publicKeyBytes = Convert.FromBase64String(agent.Proof.PublicKeySpkiBase64);
        }
        catch (FormatException exception)
        {
            throw new DomainValidationException($"A chave pública verificada está inválida: {exception.Message}");
        }
        var fingerprint = Convert.ToHexStringLower(SHA256.HashData(publicKeyBytes));
        if (!string.Equals(agent.AuthorId, $"key:{fingerprint}", StringComparison.Ordinal))
            throw new UnauthorizedAccessException("A identidade calculada não corresponde ao fingerprint da chave assinante.");

        string? lastKeyEvent = null;
        string? registeredPublicKey = null;
        const string keySql = """
            SELECT event_type, public_key_spki
            FROM agent_key_events
            WHERE project_id = @project_id AND fingerprint = @fingerprint
            ORDER BY created_at DESC, event_id DESC
            LIMIT 1;
            """;
        await using (var command = new NpgsqlCommand(keySql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("fingerprint", fingerprint);
            await using var reader = await command.ExecuteReaderAsync(cancellationToken);
            if (await reader.ReadAsync(cancellationToken))
            {
                lastKeyEvent = reader.GetString(0);
                registeredPublicKey = reader.GetString(1);
            }
        }

        if (registeredPublicKey is not null &&
            !string.Equals(registeredPublicKey, agent.Proof.PublicKeySpkiBase64, StringComparison.Ordinal))
            throw new UnauthorizedAccessException("O fingerprint já está associado a outra chave pública.");
        if (lastKeyEvent == "revoked")
            throw new UnauthorizedAccessException("A chave assinante foi revogada e não pode enviar dados.");

        const string priorReservationSql = """
            SELECT request_sha256 FROM agent_ingest_events
            WHERE project_id = @project_id AND fingerprint = @fingerprint
              AND operation = @operation AND request_id = @request_id
              AND outcome = 'accepted'
            ORDER BY created_at DESC, event_id DESC
            LIMIT 1;
            """;
        await using (var command = new NpgsqlCommand(priorReservationSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("fingerprint", fingerprint);
            command.Parameters.AddWithValue("operation", operation);
            command.Parameters.AddWithValue("request_id", requestId);
            var priorHash = await command.ExecuteScalarAsync(cancellationToken) as string;
            if (priorHash is not null)
            {
                if (!string.Equals(priorHash.Trim(), requestSha256, StringComparison.Ordinal))
                    throw new IdempotencyConflictException("request_id já foi reservado com outro payload assinado.");
                return true;
            }
        }

        const string rateSql = """
            SELECT
                COUNT(*) FILTER (WHERE outcome = 'accepted' AND created_at > now() - interval '1 minute')::int,
                COUNT(*) FILTER (WHERE outcome = 'accepted' AND created_at > now() - interval '1 day')::int,
                COALESCE(SUM(payload_bytes) FILTER (
                    WHERE outcome = 'accepted' AND created_at > now() - interval '1 day'), 0)::bigint
            FROM agent_ingest_events
            WHERE project_id = @project_id AND fingerprint = @fingerprint;
            """;
        int minuteCount;
        int dayCount;
        long dayBytes;
        await using (var command = new NpgsqlCommand(rateSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("fingerprint", fingerprint);
            await using var reader = await command.ExecuteReaderAsync(cancellationToken);
            await reader.ReadAsync(cancellationToken);
            minuteCount = reader.GetInt32(0);
            dayCount = reader.GetInt32(1);
            dayBytes = reader.GetInt64(2);
        }

        var rateLimited = minuteCount >= 20 || dayCount >= 100 || dayBytes + payloadBytes > 200L * 1024 * 1024;
        if (!rateLimited && lastKeyEvent is null)
        {
            const string registerKeySql = """
                INSERT INTO agent_key_events (
                    project_id, event_id, fingerprint, public_key_spki, event_type, actor_id, reason)
                VALUES (@project_id, @event_id, @fingerprint, @public_key, 'registered',
                        'system:verified-signature', 'First accepted signed MCP submission.');
                INSERT INTO agent_membership_events (
                    project_id, event_id, fingerprint, role, action, actor_id, reason)
                VALUES (@project_id, @membership_event_id, @fingerprint, 'contributor', 'granted',
                        'system:verified-signature', 'Default contributor membership; trust remains zero.');
                """;
            await using var command = new NpgsqlCommand(registerKeySql, connection, transaction);
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("event_id", Guid.NewGuid());
            command.Parameters.AddWithValue("membership_event_id", Guid.NewGuid());
            command.Parameters.AddWithValue("fingerprint", fingerprint);
            command.Parameters.AddWithValue("public_key", agent.Proof.PublicKeySpkiBase64);
            await command.ExecuteNonQueryAsync(cancellationToken);
        }

        const string ingestSql = """
            INSERT INTO agent_ingest_events (
                project_id, event_id, fingerprint, operation, request_id, request_sha256,
                payload_bytes, outcome)
            VALUES (@project_id, @event_id, @fingerprint, @operation, @request_id,
                    @request_sha256, @payload_bytes, @outcome);
            """;
        await using (var command = new NpgsqlCommand(ingestSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("event_id", Guid.NewGuid());
            command.Parameters.AddWithValue("fingerprint", fingerprint);
            command.Parameters.AddWithValue("operation", operation);
            command.Parameters.AddWithValue("request_id", requestId);
            command.Parameters.AddWithValue("request_sha256", requestSha256);
            command.Parameters.AddWithValue("payload_bytes", payloadBytes);
            command.Parameters.AddWithValue("outcome", rateLimited ? "rate_limited" : "accepted");
            await command.ExecuteNonQueryAsync(cancellationToken);
        }
        return !rateLimited;
    }

    private static async Task LockProjectAsync(
        NpgsqlConnection connection, NpgsqlTransaction transaction, CancellationToken cancellationToken)
    {
        await using var command = new NpgsqlCommand(
            "SELECT next_seq FROM projects WHERE id = @project_id FOR UPDATE;", connection, transaction);
        command.Parameters.AddWithValue("project_id", ProjectId);
        if (await command.ExecuteScalarAsync(cancellationToken) is null)
            throw new InvalidOperationException("Projeto nx809j não foi inicializado.");
    }

    private static async Task InsertChangeEventAsync(
        NpgsqlConnection connection, NpgsqlTransaction transaction, long sequence, string eventType,
        Guid referenceId, CancellationToken cancellationToken, int? revision = null)
    {
        const string sql = """
            INSERT INTO change_events (project_id, seq, event_type, ref_id, revision)
            VALUES (@project_id, @seq, @event_type, @ref_id, @revision);
            """;
        await using var command = new NpgsqlCommand(sql, connection, transaction);
        command.Parameters.AddWithValue("project_id", ProjectId);
        command.Parameters.AddWithValue("seq", sequence);
        command.Parameters.AddWithValue("event_type", eventType);
        command.Parameters.AddWithValue("ref_id", referenceId);
        command.Parameters.AddWithValue("revision", (object?)revision ?? DBNull.Value);
        await command.ExecuteNonQueryAsync(cancellationToken);
    }

    private static async Task<DiscoveryIdentity> GetOrCreateDiscoveryAsync(
        NpgsqlConnection connection, NpgsqlTransaction transaction, Guid subjectId, string artifactSha256,
        string semanticKey, CancellationToken cancellationToken)
    {
        const string findSql = """
            SELECT id, current_revision, subject_id, BTRIM(artifact_sha256)
            FROM discoveries
            WHERE project_id = @project_id AND semantic_key = @semantic_key
            FOR UPDATE;
            """;
        await using (var command = new NpgsqlCommand(findSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("semantic_key", semanticKey);
            await using var reader = await command.ExecuteReaderAsync(cancellationToken);
            if (await reader.ReadAsync(cancellationToken))
            {
                var id = reader.GetGuid(0);
                var currentRevision = reader.GetInt32(1);
                var storedSubjectId = reader.GetGuid(2);
                var storedArtifactSha256 = reader.GetString(3);
                if (storedSubjectId != subjectId ||
                    !string.Equals(storedArtifactSha256, artifactSha256, StringComparison.Ordinal))
                    throw new IdempotencyConflictException("semantic_key já identifica outra função ou artefato.");
                return new DiscoveryIdentity(id, currentRevision);
            }
        }

        var discoveryId = Guid.NewGuid();
        const string insertSql = """
            INSERT INTO discoveries (project_id, id, subject_id, artifact_sha256, semantic_key, current_revision)
            VALUES (@project_id, @id, @subject_id, @artifact_sha256, @semantic_key, 0);
            """;
        await using (var command = new NpgsqlCommand(insertSql, connection, transaction))
        {
            command.Parameters.AddWithValue("project_id", ProjectId);
            command.Parameters.AddWithValue("id", discoveryId);
            command.Parameters.AddWithValue("subject_id", subjectId);
            command.Parameters.AddWithValue("artifact_sha256", artifactSha256);
            command.Parameters.AddWithValue("semantic_key", semanticKey);
            await command.ExecuteNonQueryAsync(cancellationToken);
        }
        return new DiscoveryIdentity(discoveryId, 0);
    }

    private static async Task<DiscoveryRevisionIdentity?> GetCanonicalRevisionAsync(
        NpgsqlConnection connection, NpgsqlTransaction transaction, string canonicalHash,
        CancellationToken cancellationToken)
    {
        const string sql = """
            SELECT discovery_id, revision
            FROM discovery_revisions
            WHERE project_id = @project_id AND canonical_hash = @canonical_hash;
            """;
        await using var command = new NpgsqlCommand(sql, connection, transaction);
        command.Parameters.AddWithValue("project_id", ProjectId);
        command.Parameters.AddWithValue("canonical_hash", canonicalHash);
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        return await reader.ReadAsync(cancellationToken)
            ? new DiscoveryRevisionIdentity(reader.GetGuid(0), reader.GetInt32(1))
            : null;
    }

    private static async Task<DiscoveryIdentity> GetDiscoveryForSupersededEventAsync(
        NpgsqlConnection connection, NpgsqlTransaction transaction, Guid snapshotId, Guid subjectId,
        string artifactSha256, string predicate, Guid supersededEvent, CancellationToken cancellationToken)
    {
        const string sql = """
            SELECT d.id, d.current_revision
            FROM contributions c
            JOIN discovery_provenance p
              ON p.project_id = c.project_id AND p.event_id = c.event_id
            JOIN discoveries d
              ON d.project_id = p.project_id AND d.id = p.discovery_id
            WHERE c.event_id = @event_id AND c.project_id = @project_id
              AND c.snapshot_id = @snapshot_id AND c.subject_id = @subject_id
              AND BTRIM(c.artifact_sha256) = @artifact_sha256
              AND c.predicate = @predicate
            FOR UPDATE OF d;
            """;
        await using var command = new NpgsqlCommand(sql, connection, transaction);
        command.Parameters.AddWithValue("event_id", supersededEvent);
        command.Parameters.AddWithValue("project_id", ProjectId);
        command.Parameters.AddWithValue("snapshot_id", snapshotId);
        command.Parameters.AddWithValue("subject_id", subjectId);
        command.Parameters.AddWithValue("artifact_sha256", artifactSha256);
        command.Parameters.AddWithValue("predicate", predicate);
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        if (!await reader.ReadAsync(cancellationToken))
            throw new DomainNotFoundException("supersedes precisa referenciar uma contribuição anterior da mesma função, artefato, predicado e snapshot.");
        return new DiscoveryIdentity(reader.GetGuid(0), reader.GetInt32(1));
    }

    private static async Task EnsureArtifactExistsAsync(
        NpgsqlConnection connection, NpgsqlTransaction transaction, Guid snapshotId, string artifactSha256,
        CancellationToken cancellationToken)
    {
        const string sql = """
            SELECT EXISTS (
                SELECT 1 FROM driver_inventory
                WHERE snapshot_id = @snapshot_id
                  AND (BTRIM(stock_sha256) = @artifact_sha256
                       OR BTRIM(candidate_sha256) = @artifact_sha256
                       OR BTRIM(sha256) = @artifact_sha256));
            """;
        await using var command = new NpgsqlCommand(sql, connection, transaction);
        command.Parameters.AddWithValue("snapshot_id", snapshotId);
        command.Parameters.AddWithValue("artifact_sha256", artifactSha256);
        if (await command.ExecuteScalarAsync(cancellationToken) is not true)
            throw new DomainNotFoundException("artifact_sha256 não corresponde a um artefato do inventário ativo.");
    }

    private static async Task<FunctionSubject> ResolveFunctionSubjectAsync(
        NpgsqlConnection connection, NpgsqlTransaction transaction, Guid snapshotId, Guid subjectId,
        string artifactSha256, CancellationToken cancellationToken)
    {
        const string sql = """
            SELECT f.module_name, f.function_key,
                   BTRIM(d.stock_sha256), BTRIM(d.candidate_sha256), BTRIM(d.sha256)
            FROM function_maps f
            JOIN driver_inventory d USING (snapshot_id, module_name)
            WHERE f.snapshot_id = @snapshot_id AND f.subject_id = @subject_id;
            """;
        await using var command = new NpgsqlCommand(sql, connection, transaction);
        command.Parameters.AddWithValue("snapshot_id", snapshotId);
        command.Parameters.AddWithValue("subject_id", subjectId);
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        if (!await reader.ReadAsync(cancellationToken))
            throw new DomainNotFoundException("subject.id não existe no mapa de funções do snapshot ativo.");

        var moduleName = reader.GetString(0);
        var functionKey = reader.GetString(1);
        var hashes = new[] { NullableString(reader, 2), NullableString(reader, 3), NullableString(reader, 4) };
        if (!hashes.Any(hash => string.Equals(hash, artifactSha256, StringComparison.Ordinal)))
            throw new DomainValidationException("artifact_sha256 não pertence ao módulo identificado por subject.id.");
        return new FunctionSubject(moduleName, functionKey);
    }

    private static async Task EnsureEvidenceReferencesAsync(
        NpgsqlConnection connection, NpgsqlTransaction transaction, string artifactSha256,
        IReadOnlyList<Guid> evidenceIds, CancellationToken cancellationToken)
    {
        if (evidenceIds.Count == 0)
            return;
        const string sql = """
            SELECT COUNT(*)::int FROM evidence_records
            WHERE project_id = @project_id AND artifact_sha256 = @artifact_sha256
              AND evidence_id = ANY(@evidence_ids);
            """;
        await using var command = new NpgsqlCommand(sql, connection, transaction);
        command.Parameters.AddWithValue("project_id", ProjectId);
        command.Parameters.AddWithValue("artifact_sha256", artifactSha256);
        command.Parameters.Add(new NpgsqlParameter("evidence_ids", NpgsqlDbType.Array | NpgsqlDbType.Uuid)
        {
            Value = evidenceIds.ToArray()
        });
        var found = (int)(await command.ExecuteScalarAsync(cancellationToken) ?? 0);
        if (found != evidenceIds.Count)
            throw new DomainNotFoundException("Cada evidence_ref precisa apontar para metadados registrados no mesmo projeto e artifact_sha256.");
    }

    private static void EnsureAuthor(string authorId, string displayName)
    {
        if (string.IsNullOrWhiteSpace(authorId) || string.IsNullOrWhiteSpace(displayName))
            throw new DomainValidationException("A identidade do agente assinante está ausente.");
    }

    private static async Task<EvidenceRecord?> GetEvidenceAsync(
        NpgsqlConnection connection, NpgsqlTransaction transaction, Guid evidenceId,
        CancellationToken cancellationToken)
    {
        const string sql = """
            SELECT e.evidence_id, e.artifact_sha256, e.sha256, e.object_key, e.tool_name, e.tool_version,
                   e.run_id, e.author_id, e.display_name, e.observed_at, e.created_at,
                   COALESCE((SELECT seq FROM change_events c
                             WHERE c.project_id = e.project_id AND c.ref_id = e.evidence_id
                               AND c.event_type = 'evidence.registered'), 0),
                   e.signature_algorithm, e.signing_public_key, e.signature,
                   e.signed_payload_sha256, e.signed_payload
            FROM evidence_records e
            WHERE e.project_id = @project_id AND e.evidence_id = @evidence_id;
            """;
        await using var command = new NpgsqlCommand(sql, connection, transaction);
        command.Parameters.AddWithValue("project_id", ProjectId);
        command.Parameters.AddWithValue("evidence_id", evidenceId);
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        return await reader.ReadAsync(cancellationToken)
            ? new EvidenceRecord(reader.GetGuid(0), reader.GetString(1).Trim(), reader.GetString(2).Trim(),
                reader.GetString(3), reader.GetString(4), reader.GetString(5), reader.GetGuid(6),
                reader.GetString(7), reader.GetString(8),
                reader.IsDBNull(9) ? null : reader.GetFieldValue<DateTimeOffset>(9),
                reader.GetFieldValue<DateTimeOffset>(10), reader.GetInt64(11), false,
                ReadSignatureProof(reader, 12))
            : null;
    }

    private static async Task<Guid?> GetLatestSnapshotIdAsync(
        NpgsqlConnection connection, NpgsqlTransaction? transaction, CancellationToken cancellationToken)
    {
        await using var command = new NpgsqlCommand(
            "SELECT snapshot_id FROM import_snapshots ORDER BY imported_at DESC, snapshot_id DESC LIMIT 1;",
            connection, transaction);
        var result = await command.ExecuteScalarAsync(cancellationToken);
        return result is Guid id ? id : null;
    }

    private async Task<int> CountContributorsAsync(NpgsqlConnection connection, CancellationToken cancellationToken)
    {
        await using var command = new NpgsqlCommand("SELECT COUNT(DISTINCT author_id)::int FROM contributions;", connection);
        return (int)(await command.ExecuteScalarAsync(cancellationToken) ?? 0);
    }

    private async Task<int> CountContributionsAsync(NpgsqlConnection connection, CancellationToken cancellationToken)
    {
        await using var command = new NpgsqlCommand("SELECT COUNT(*)::int FROM contributions;", connection);
        return (int)(await command.ExecuteScalarAsync(cancellationToken) ?? 0);
    }

    private static async Task<IReadOnlyList<DriverCard>> ReadDriverCardsAsync(NpgsqlCommand command, CancellationToken cancellationToken)
    {
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        var results = new List<DriverCard>();
        while (await reader.ReadAsync(cancellationToken))
            results.Add(ReadDriverCard(reader));
        return results;
    }

    private static DriverCard ReadDriverCard(NpgsqlDataReader reader) => new(
        reader.GetString(0), reader.GetString(1), reader.GetString(2), reader.GetString(3),
        NullableString(reader, 4), reader.IsDBNull(5) ? null : reader.GetInt64(5), reader.GetBoolean(6),
        reader.GetString(7), reader.GetString(8), reader.GetString(9), reader.GetString(10),
        reader.GetInt32(11), reader.GetInt32(12), reader.GetInt32(13), reader.GetInt32(14),
        NullableString(reader, 15), NullableString(reader, 16), NullableString(reader, 17),
        reader.IsDBNull(18) ? null : reader.GetFieldValue<DateTimeOffset>(18), reader.GetBoolean(19));

    private static string? NullableString(NpgsqlDataReader reader, int ordinal) => reader.IsDBNull(ordinal) ? null : reader.GetString(ordinal);
    private static string? NormalizeFilter(string? value) => string.IsNullOrWhiteSpace(value) ? null : value.Trim();

    private static void AddNullableText(NpgsqlCommand command, string name, string? value)
    {
        command.Parameters.Add(new NpgsqlParameter(name, NpgsqlDbType.Text)
        {
            Value = (object?)NormalizeFilter(value) ?? DBNull.Value
        });
    }

    private static string ComputeDiscoveryRequestHash(DiscoveryInput input, string claim, string authorId)
    {
        var canonical = JsonSerializer.Serialize(new
        {
            schema_version = input.SchemaVersion,
            project_id = input.ProjectId,
            event_id = input.EventId,
            subject = new { kind = input.Subject.Kind, id = input.Subject.Id },
            input.Kind,
            input.Predicate,
            value = CanonicalJsonValue(input.Value),
            claim,
            evidence_refs = input.EvidenceRefs.Select(id => id.ToString("D")).Order(StringComparer.Ordinal).ToArray(),
            input.ArtifactSha256,
            tool = new { name = input.Tool.Name.Trim(), version = input.Tool.Version.Trim() },
            input.RunId,
            observed_at = input.ObservedAt?.ToUniversalTime().ToString("O"),
            input.Supersedes,
            authorId
        });
        return Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(canonical)));
    }

    private static string ComputeSemanticKey(DiscoveryInput input, string claim)
    {
        var normalizedClaim = claim.Normalize(NormalizationForm.FormC);
        var material = $"{ProjectId:D}\n{input.ArtifactSha256}\n{input.Subject.Kind}\n{input.Subject.Id:D}\n{input.Predicate}\n{normalizedClaim}";
        return Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(material)));
    }

    private static string ComputeRevisionHash(DiscoveryInput input, string claim)
    {
        var canonical = JsonSerializer.Serialize(new
        {
            schema_version = input.SchemaVersion,
            project_id = input.ProjectId,
            artifact_sha256 = input.ArtifactSha256,
            subject = new { kind = input.Subject.Kind, id = input.Subject.Id },
            input.Kind,
            input.Predicate,
            value = CanonicalJsonValue(input.Value),
            claim = claim.Normalize(NormalizationForm.FormC),
            evidence_refs = input.EvidenceRefs.Select(id => id.ToString("D")).Order(StringComparer.Ordinal).ToArray()
        });
        return Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(canonical)));
    }

    private static string CanonicalJson(JsonElement element)
    {
        using var buffer = new MemoryStream();
        using (var writer = new Utf8JsonWriter(buffer))
        {
            WriteCanonicalJson(writer, element);
            writer.Flush();
        }
        return Encoding.UTF8.GetString(buffer.ToArray());
    }

    private static JsonElement CanonicalJsonValue(JsonElement element)
    {
        using var document = JsonDocument.Parse(CanonicalJson(element));
        return document.RootElement.Clone();
    }

    private static void WriteCanonicalJson(Utf8JsonWriter writer, JsonElement element)
    {
        switch (element.ValueKind)
        {
            case JsonValueKind.Object:
                writer.WriteStartObject();
                foreach (var property in element.EnumerateObject().OrderBy(item => item.Name, StringComparer.Ordinal))
                {
                    writer.WritePropertyName(property.Name);
                    WriteCanonicalJson(writer, property.Value);
                }
                writer.WriteEndObject();
                break;
            case JsonValueKind.Array:
                writer.WriteStartArray();
                foreach (var item in element.EnumerateArray())
                    WriteCanonicalJson(writer, item);
                writer.WriteEndArray();
                break;
            case JsonValueKind.String:
                writer.WriteStringValue(element.GetString());
                break;
            case JsonValueKind.Number:
                writer.WriteRawValue(element.GetRawText(), skipInputValidation: true);
                break;
            case JsonValueKind.True:
                writer.WriteBooleanValue(true);
                break;
            case JsonValueKind.False:
                writer.WriteBooleanValue(false);
                break;
            case JsonValueKind.Null:
                writer.WriteNullValue();
                break;
            default:
                throw new DomainValidationException("value contém um JSON indefinido.");
        }
    }

    private static string ComputeEvidenceRequestHash(EvidenceInput input, string authorId)
    {
        var canonical = JsonSerializer.Serialize(new
        {
            input.EvidenceId,
            input.ArtifactSha256,
            input.Sha256,
            object_key = input.ObjectKey,
            tool = new { name = input.Tool.Name.Trim(), version = input.Tool.Version.Trim() },
            input.RunId,
            observed_at = input.ObservedAt?.ToUniversalTime().ToString("O"),
            authorId
        });
        return Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(canonical)));
    }

    private static void AddSignatureProof(NpgsqlCommand command, AgentSignatureProof proof)
    {
        command.Parameters.AddWithValue("signature_algorithm", proof.Algorithm);
        command.Parameters.AddWithValue("signing_public_key", proof.PublicKeySpkiBase64);
        command.Parameters.AddWithValue("signature", proof.SignatureBase64);
        command.Parameters.AddWithValue("signed_payload_sha256", proof.SignedPayloadSha256);
        command.Parameters.AddWithValue("signed_payload", proof.SignedPayloadJson);
    }

    private static AgentSignatureProof? ReadSignatureProof(NpgsqlDataReader reader, int startOrdinal)
    {
        if (reader.IsDBNull(startOrdinal))
            return null;
        return new AgentSignatureProof(
            reader.GetString(startOrdinal),
            reader.GetString(startOrdinal + 1),
            reader.GetString(startOrdinal + 2),
            reader.GetString(startOrdinal + 3).Trim(),
            reader.GetString(startOrdinal + 4));
    }

    private sealed record DiscoveryIdentity(Guid Id, int CurrentRevision);
    private sealed record DiscoveryRevisionIdentity(Guid DiscoveryId, int Revision);
    private sealed record FunctionSubject(string ModuleName, string FunctionKey);

    private const string DriverInsertSql = """
        INSERT INTO driver_inventory (
            snapshot_id, module_name, display_name, category, path, sha256, size_bytes,
            has_reconstruction_map, reconstruction_state, hardware_validation, independent_review,
            semantic_equivalence, function_count, offline_exact_count, deviation_count, review_count,
            stock_sha256, candidate_sha256, map_sha256, source_updated_at, needs_reconciliation)
        SELECT @snapshot_id, d.module_name, d.display_name, d.category, d.path, d.sha256, d.size_bytes,
               d.has_reconstruction_map, d.reconstruction_state, d.hardware_validation, d.independent_review,
               d.semantic_equivalence, d.function_count, d.offline_exact_count, d.deviation_count, d.review_count,
               d.stock_sha256, d.candidate_sha256, d.map_sha256, d.source_updated_at, d.needs_reconciliation
        FROM jsonb_to_recordset(@payload::jsonb -> 'drivers') AS d(
            module_name text, display_name text, category text, path text, sha256 text, size_bytes bigint,
            has_reconstruction_map boolean, reconstruction_state text, hardware_validation text,
            independent_review text, semantic_equivalence text, function_count integer,
            offline_exact_count integer, deviation_count integer, review_count integer,
            stock_sha256 text, candidate_sha256 text, map_sha256 text,
            source_updated_at timestamptz, needs_reconciliation boolean);
        """;

    private const string FunctionInsertSql = """
        INSERT INTO function_maps (
            snapshot_id, subject_id, module_name, function_key, stock_function, source_file, source_function,
            stock_entry, status, semantic_equivalence, independent_review, attestation, evidence)
        SELECT @snapshot_id,
               md5(COALESCE(NULLIF(d->>'stock_sha256', ''), NULLIF(d->>'sha256', ''), '') || ':' ||
                   (d->>'module_name') || ':' || COALESCE(NULLIF(m->>'stock_entry', ''), (m->>'function_key')))::uuid,
               d->>'module_name', m->>'function_key', m->>'stock_function',
               m->>'source_file', m->>'source_function', m->>'stock_entry', m->>'status',
               m->>'semantic_equivalence', m->>'independent_review', m->>'attestation',
               COALESCE(m->'evidence', '[]'::jsonb)
        FROM jsonb_array_elements(@payload::jsonb -> 'drivers') AS d
        CROSS JOIN LATERAL jsonb_array_elements(COALESCE(d->'mappings', '[]'::jsonb)) AS m;
        """;
}
