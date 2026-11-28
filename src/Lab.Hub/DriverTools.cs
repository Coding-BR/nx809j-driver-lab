using System.ComponentModel;
using System.Security.Claims;
using Lab.Core;
using Lab.Persistence;
using Microsoft.AspNetCore.SignalR;
using ModelContextProtocol.Server;

namespace Lab.Hub;

[McpServerToolType]
public sealed class DriverTools(LabDatabase database, IHubContext<KnowledgeHub> hub)
{
    [McpServerTool(Name = "get_project_status", UseStructuredContent = true),
     Description("Retorna o estado agregado do projeto NX809J e a proveniência do snapshot importado.")]
    public Task<DashboardOverview> GetProjectStatus(CancellationToken cancellationToken = default) =>
        database.GetOverviewAsync(cancellationToken);

    [McpServerTool(Name = "get_snapshot", UseStructuredContent = true),
     Description("Retorna a proveniência do snapshot ativo ou de um snapshot indicado.")]
    public Task<SnapshotSummary?> GetSnapshot(
        [Description("UUID opcional do snapshot. Sem valor, retorna o snapshot mais recente.")] Guid? snapshotId = null,
        CancellationToken cancellationToken = default) =>
        database.GetSnapshotAsync(snapshotId, cancellationToken);

    [McpServerTool(Name = "search_drivers", UseStructuredContent = true),
     Description("Busca módulos do inventário NX809J e seus estados documentados. Estados de mapa não provam equivalência nem teste físico.")]
    public Task<IReadOnlyList<DriverCard>> SearchDrivers(
        [Description("Filtro opcional por nome do módulo ou texto de exibição.")] string? query = null,
        [Description("Filtro opcional por estado: INCOMPLETE ou NOT_STARTED.")] string? state = null,
        [Description("Máximo de resultados entre 1 e 100.")] int limit = 25,
        CancellationToken cancellationToken = default) =>
        database.GetDriversAsync(query, state, null, limit, 0, cancellationToken);

    [McpServerTool(Name = "get_driver_status", UseStructuredContent = true),
     Description("Retorna status, hashes e contagens declaradas no mapa canônico do módulo.")]
    public Task<DriverCard?> GetDriverStatus(
        [Description("Nome exato do módulo, por exemplo zte_tpd ou zte_ir.")] string moduleName,
        CancellationToken cancellationToken = default) => database.GetDriverAsync(moduleName, cancellationToken);

    [McpServerTool(Name = "search_functions", UseStructuredContent = true),
     Description("Busca funções do mapa de reconstrução por nome, endereço e status de origem.")]
    public Task<IReadOnlyList<FunctionMapEntry>> SearchFunctions(
        [Description("Nome exato do módulo.")] string moduleName,
        [Description("Filtro opcional de nome, endereço ou símbolo.")] string? query = null,
        [Description("Filtro opcional pelo status registrado no mapa.")] string? status = null,
        [Description("Máximo de resultados entre 1 e 200.")] int limit = 50,
        [Description("Quantidade de registros a pular para obter outra página.")] int offset = 0,
        CancellationToken cancellationToken = default) =>
        database.GetFunctionsAsync(moduleName, query, status, limit, offset, cancellationToken);

    [McpServerTool(Name = "get_function_evidence", UseStructuredContent = true),
     Description("Retorna identidade estável, estado e referências estáticas de uma função específica.")]
    public Task<FunctionMapEntry?> GetFunctionEvidence(
        [Description("Nome exato do módulo.")] string moduleName,
        [Description("Chave exata da função no mapa, por exemplo cleanup_module@001315e0.")] string functionKey,
        CancellationToken cancellationToken = default) =>
        database.GetFunctionEvidenceAsync(moduleName, functionKey, cancellationToken);

    [McpServerTool(Name = "get_dependencies", UseStructuredContent = true),
     Description("Retorna relações de dependência somente se estiverem capturadas. Para os mapas importados sem essa relação, informa NOT_CAPTURED sem inferir dependências.")]
    public Task<DependencyReport?> GetDependencies(
        [Description("Nome exato do módulo.")] string moduleName,
        CancellationToken cancellationToken = default) =>
        database.GetDependenciesAsync(moduleName, cancellationToken);

    [McpServerTool(Name = "search_contributions", UseStructuredContent = true),
     Description("Consulta contribuições submetidas, autores, evidências e estado de revisão.")]
    public Task<IReadOnlyList<ContributionActivity>> SearchContributions(
        [Description("Filtro opcional pelo nome do módulo.")] string? moduleName = null,
        [Description("Filtro opcional por identificador ou nome do colaborador.")] string? contributor = null,
        [Description("Máximo de resultados entre 1 e 100.")] int limit = 25,
        CancellationToken cancellationToken = default) =>
        database.GetContributionsAsync(moduleName, contributor, limit, cancellationToken);

    [McpServerTool(Name = "get_changes", UseStructuredContent = true),
     Description("Consulta eventos novos do feed depois de uma sequência conhecida.")]
    public Task<IReadOnlyList<ChangeEvent>> GetChanges(
        [Description("Retorna somente eventos com seq maior que esse valor.")] long after = 0,
        [Description("Máximo de 100 eventos.")] int limit = 50,
        CancellationToken cancellationToken = default) =>
        database.GetChangesAsync(after, limit, cancellationToken);

    [McpServerTool(Name = "get_evidence", UseStructuredContent = true),
     Description("Consulta metadados de uma evidência registrada. O Hub não armazena nem entrega o arquivo binário.")]
    public Task<EvidenceRecord?> GetEvidence(
        [Description("UUID da evidência.")] Guid evidenceId,
        CancellationToken cancellationToken = default) =>
        database.GetEvidenceAsync(evidenceId, cancellationToken);

    [McpServerTool(Name = "register_evidence", UseStructuredContent = true),
     Description("Registra metadados e hash de uma evidência localizável, sem fazer upload do binário. event_id/evidence_id é idempotente.")]
    public async Task<EvidenceRecord> RegisterEvidence(
        [Description("Metadados de evidência conforme evidence.v1.")] EvidenceInput evidence,
        ClaimsPrincipal principal,
        CancellationToken cancellationToken = default)
    {
        var (authorId, displayName) = GetAuthor(principal);
        var result = await database.RegisterEvidenceAsync(evidence, authorId, displayName, cancellationToken);
        if (!result.Duplicate)
        {
            await hub.Clients.Group(KnowledgeHub.ProjectGroup).SendAsync(
                "knowledge.changed", new { project_id = "nx809j", latest_seq = result.Sequence }, cancellationToken);
        }
        return result;
    }

    [McpServerTool(Name = "submit_discovery", UseStructuredContent = true),
     Description("Registra o envelope discovery.v1 com subject, predicate, value, UUIDs de evidência e artefato confirmado. Resultados exigem evidências registradas; autoria vem do contexto MCP, a revisão fica pendente e nenhum driver é promovido automaticamente.")]
    public async Task<SubmissionResult> SubmitDiscovery(
        [Description("Envelope discovery.v1 conforme contracts/discovery.v1.schema.json.")] DiscoveryInput discovery,
        ClaimsPrincipal principal,
        CancellationToken cancellationToken = default)
    {
        var (authorId, displayName) = GetAuthor(principal);
        var result = await database.SubmitDiscoveryAsync(discovery, authorId, displayName, cancellationToken);
        if (!result.Duplicate)
        {
            await hub.Clients.Group(KnowledgeHub.ProjectGroup).SendAsync(
                "knowledge.changed", new { project_id = "nx809j", latest_seq = result.Sequence }, cancellationToken);
        }
        return result;
    }

    private static (string AuthorId, string DisplayName) GetAuthor(ClaimsPrincipal principal)
    {
        var authorId = principal.FindFirstValue(ClaimTypes.NameIdentifier)
            ?? throw new UnauthorizedAccessException("Identidade autenticada necessária para registrar dados via MCP.");
        var displayName = principal.Identity?.Name
            ?? throw new UnauthorizedAccessException("Perfil autenticado sem nome de exibição.");
        return (authorId, displayName);
    }
}
