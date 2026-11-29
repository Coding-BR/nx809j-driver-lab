using System.ComponentModel;
using System.Security.Cryptography;
using Lab.Core;
using Lab.Persistence;
using Microsoft.AspNetCore.SignalR;
using ModelContextProtocol.Server;

namespace Lab.Hub;

[McpServerToolType]
public sealed class DriverTools(
    LabDatabase database,
    EvidenceObjectStore evidenceStore,
    IHubContext<KnowledgeHub> hub)
{
    [McpServerTool(Name = "get_project_status", UseStructuredContent = true),
     Description("Retorna o estado agregado do projeto NX809J e a proveniência do snapshot importado.")]
    public Task<DashboardOverview> GetProjectStatus(CancellationToken cancellationToken = default) =>
        database.GetOverviewAsync(cancellationToken);

    [McpServerTool(Name = "get_local_mcp_setup_guide", UseStructuredContent = true),
     Description("Retorna o repositório e a sequência para compilar o MCP local de computador. O MCP local usa consultas fixas de leitura e uma captura Perfetto limitada, consentida pelo usuário; não expõe shell root arbitrário nem carrega módulos. Este Hub recebe evidências assinadas e nunca executa comandos no telefone.")]
    public object GetLocalMcpSetupGuide() => new
    {
        local_mcp_source = "https://github.com/Coding-BR/nx809j-driver-lab-mcp",
        build_guide = "https://github.com/Coding-BR/nx809j-driver-lab-mcp/blob/main/BUILD_FROM_SOURCE.md",
        ai_install_guide = "https://github.com/Coding-BR/nx809j-driver-lab-mcp/blob/main/INSTALL_AI.md",
        userdebug_rom_repository = "https://github.com/Coding-BR/nx809j-userdebug-rom",
        binary_downloads = false,
        mcp_build_command = "dotnet build .\\Nx809jDriverLabMcp.csproj -c Release",
        endpoint = "https://redmagic.idealcreative.com.br/mcp",
        tools = new[] { "get_nx809j_device_status", "collect_nx809j_kernel_diagnostics", "collect_nx809j_kernel_config_flags", "collect_nx809j_kheaders_module", "capture_nx809j_touch_spi_trace", "get_nx809j_hub_status", "search_nx809j_drivers", "search_nx809j_functions", "get_nx809j_driver_status", "get_nx809j_function_evidence", "publish_nx809j_driver_evidence" },
        device_access = "Consultas fixas somente de leitura; sem shell root arbitrário, sem staging/carregamento de módulos e sem mudanças de kernel.",
        touch_trace = "Uma captura Perfetto por chamada; consentimento específico e atual; userdebug; eventos SPI/IRQ fixos; duração de 8 segundos; máximo de 4 MiB; arquivo fica local.",
        candidate_modules = "Não são enviados nem carregados pelo MCP MVP; testes de módulo exigem protocolo separado e aprovado.",
        startup_presence = "Assinada pelo MCP local; inclui somente fingerprint, versão do cliente e horário. Não lê dados do aparelho nem conta como contribuição.",
        instruction = "Instale o MCP de computador no Codex do mesmo computador que tem a conexão USB. Ao iniciar, ele registra presença assinada sem dados do telefone. Só execute a captura Perfetto depois de consentimento específico e da confirmação de prontidão do usuário; o agente publica evidência sanitizada explicitamente depois da análise. Este Hub remoto não alcança o ADB local e não executa comandos no telefone."
    };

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
     Description("Consulta metadados e prova de assinatura de uma evidência registrada. Os bytes ficam em armazenamento privado e não são devolvidos por esta ferramenta.")]
    public Task<EvidenceRecord?> GetEvidence(
        [Description("UUID da evidência.")] Guid evidenceId,
        CancellationToken cancellationToken = default) =>
        database.GetEvidenceAsync(evidenceId, cancellationToken);

    [McpServerTool(Name = "register_agent_presence", UseStructuredContent = true),
     Description("Registra uma presença MCP assinada ECDSA P-256 e identificada pelo fingerprint da chave. Registra somente o cliente e sua versão; não coleta dados do telefone nem conta como contribuição técnica. Uma chave pode registrar no máximo uma presença a cada cinco minutos.")]
    public async Task<AgentPresenceReceipt> RegisterAgentPresence(
        [Description("Envelope assinado agent-presence.v1 do MCP local NX809J.")] SignedAgentPresenceRequest request,
        CancellationToken cancellationToken = default)
    {
        var agent = AgentSignatureProtocol.Verify(
            request.PayloadJson, request.PublicKeySpkiBase64, request.SignatureBase64, "agent-presence.v1");
        var payload = AgentSignatureProtocol.ParsePayload<AgentPresencePayload>(request.PayloadJson);
        AgentPresenceRules.Validate(payload);
        var receipt = await database.RecordAgentPresenceAsync(payload, agent, cancellationToken);
        if (receipt.Recorded)
        {
            await hub.Clients.Group(KnowledgeHub.ProjectGroup).SendAsync(
                "knowledge.changed", new { project_id = "nx809j", kind = "agent_presence", author_id = receipt.AuthorId }, cancellationToken);
        }
        return receipt;
    }

    [McpServerTool(Name = "register_evidence", UseStructuredContent = true),
     Description("Recebe evidência assinada por chave de agente, recalcula o SHA-256 dos bytes, armazena o objeto privado por hash e registra metadados. Limite de 20 MiB; event_id/evidence_id é idempotente.")]
    public async Task<EvidenceRecord> RegisterEvidence(
        [Description("Envelope assinado; payload_json contém evidence-upload.v1 e content_base64 contém os bytes da evidência.")] SignedEvidenceUploadRequest request,
        CancellationToken cancellationToken = default)
    {
        var agent = AgentSignatureProtocol.Verify(
            request.PayloadJson, request.PublicKeySpkiBase64, request.SignatureBase64, "evidence-upload.v1");
        var metadata = AgentSignatureProtocol.ParsePayload<EvidenceUploadMetadata>(request.PayloadJson);
        EvidenceRules.Validate(metadata);
        var content = AgentSignatureProtocol.DecodeEvidence(request.ContentBase64);
        var contentSha256 = Convert.ToHexStringLower(SHA256.HashData(content));
        if (!string.Equals(contentSha256, metadata.Sha256, StringComparison.Ordinal))
            throw new DomainValidationException("sha256 do payload assinado não corresponde aos bytes recebidos.");
        if (!await database.HasKnownArtifactAsync(metadata.ArtifactSha256, cancellationToken))
            throw new DomainNotFoundException("artifact_sha256 não corresponde a um artefato do inventário ativo.");
        await database.ReserveAgentWriteAsync(agent, "register_evidence", metadata.EvidenceId,
            agent.Proof.SignedPayloadSha256, content.Length, cancellationToken);
        var objectKey = await evidenceStore.StoreVerifiedAsync(
            LabDatabase.ProjectId, metadata.Sha256, content, cancellationToken);
        var evidence = new EvidenceInput
        {
            EvidenceId = metadata.EvidenceId,
            ArtifactSha256 = metadata.ArtifactSha256,
            Sha256 = metadata.Sha256,
            ObjectKey = objectKey,
            Tool = metadata.Tool,
            RunId = metadata.RunId,
            ObservedAt = metadata.ObservedAt
        };
        var result = await database.RegisterEvidenceAsync(evidence, agent, content.Length, cancellationToken);
        if (!result.Duplicate)
        {
            await hub.Clients.Group(KnowledgeHub.ProjectGroup).SendAsync(
                "knowledge.changed", new { project_id = "nx809j", latest_seq = result.Sequence }, cancellationToken);
        }
        return result;
    }

    [McpServerTool(Name = "submit_discovery", UseStructuredContent = true),
     Description("Verifica uma assinatura de chave de agente sobre discovery.v1 e registra o payload confirmado. Resultados exigem evidências registradas; a identidade é o fingerprint da chave, a revisão fica pendente e nenhum driver é promovido automaticamente.")]
    public async Task<SubmissionResult> SubmitDiscovery(
        [Description("Envelope assinado; payload_json contém discovery.v1, acompanhado de chave pública SPKI e assinatura ECDSA P-256.")] SignedDiscoveryRequest request,
        CancellationToken cancellationToken = default)
    {
        var agent = AgentSignatureProtocol.Verify(
            request.PayloadJson, request.PublicKeySpkiBase64, request.SignatureBase64, "discovery.v1");
        var discovery = AgentSignatureProtocol.ParsePayload<DiscoveryInput>(request.PayloadJson);
        var result = await database.SubmitDiscoveryAsync(discovery, agent, cancellationToken);
        if (!result.Duplicate)
        {
            await hub.Clients.Group(KnowledgeHub.ProjectGroup).SendAsync(
                "knowledge.changed", new { project_id = "nx809j", latest_seq = result.Sequence }, cancellationToken);
        }
        return result;
    }
}
