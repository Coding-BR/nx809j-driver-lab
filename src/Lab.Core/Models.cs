using System.ComponentModel.DataAnnotations;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace Lab.Core;

public sealed record DriverCard(
    string ModuleName,
    string DisplayName,
    string Category,
    string Path,
    string? Sha256,
    long? SizeBytes,
    bool HasReconstructionMap,
    string ReconstructionState,
    string HardwareValidation,
    string IndependentReview,
    string SemanticEquivalence,
    int FunctionCount,
    int OfflineExactCount,
    int DeviationCount,
    int ReviewCount,
    string? StockSha256,
    string? CandidateSha256,
    string? MapSha256,
    DateTimeOffset? SourceUpdatedAt,
    bool NeedsReconciliation);

public sealed record FunctionMapEntry(
    Guid SubjectId,
    string FunctionKey,
    string? StockFunction,
    string? SourceFile,
    string? SourceFunction,
    string? StockEntry,
    string Status,
    string? SemanticEquivalence,
    string? IndependentReview,
    string? Attestation,
    IReadOnlyList<string> Evidence);

public sealed record SnapshotSummary(
    Guid SnapshotId,
    string SourceRepo,
    string SourceHead,
    bool SourceWorktreeClean,
    int DirtyItemCount,
    string SourceManifestSha256,
    DateTimeOffset ImportedAt,
    int InventoryModuleCount,
    int MappedDriverCount,
    int MappedFunctionCount,
    string SourceStatus,
    string KernelVersion,
    string KernelSourceRoot,
    string KernelSourceStatus,
    string? KernelSourceManifestSha256,
    int KernelManifestFileCount,
    int KernelBoardFileCount);

public sealed record KernelTargetImport(
    [property: System.Text.Json.Serialization.JsonPropertyName("version")] string Version,
    [property: System.Text.Json.Serialization.JsonPropertyName("source_root")] string SourceRoot,
    [property: System.Text.Json.Serialization.JsonPropertyName("source_status")] string SourceStatus,
    [property: System.Text.Json.Serialization.JsonPropertyName("source_manifest_sha256")] string SourceManifestSha256,
    [property: System.Text.Json.Serialization.JsonPropertyName("manifest_file_count")] int ManifestFileCount,
    [property: System.Text.Json.Serialization.JsonPropertyName("board_file_count")] int BoardFileCount);

public sealed record DependencyReport(
    string ModuleName,
    string State,
    string Detail,
    IReadOnlyList<string> Dependencies);

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed record DiscoverySubject(
    [property: Required, System.Text.Json.Serialization.JsonPropertyName("kind")] string Kind,
    [property: Required, System.Text.Json.Serialization.JsonPropertyName("id")] Guid Id);

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed record DiscoveryTool(
    [property: Required, StringLength(80, MinimumLength = 1), System.Text.Json.Serialization.JsonPropertyName("name")] string Name,
    [property: Required, StringLength(80, MinimumLength = 1), System.Text.Json.Serialization.JsonPropertyName("version")] string Version);

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed record EvidenceInput
{
    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("evidence_id")]
    public Guid EvidenceId { get; init; }

    [Required, StringLength(64, MinimumLength = 64)]
    [System.Text.Json.Serialization.JsonPropertyName("artifact_sha256")]
    public string ArtifactSha256 { get; init; } = "";

    [Required, StringLength(64, MinimumLength = 64)]
    [System.Text.Json.Serialization.JsonPropertyName("sha256")]
    public string Sha256 { get; init; } = "";

    [Required, StringLength(1024, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("object_key")]
    public string ObjectKey { get; init; } = "";

    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("tool")]
    public DiscoveryTool Tool { get; init; } = new("", "");

    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("run_id")]
    public Guid RunId { get; init; }

    [System.Text.Json.Serialization.JsonPropertyName("observed_at")]
    public DateTimeOffset? ObservedAt { get; init; }
}

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed record EvidenceUploadMetadata
{
    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("evidence_id")]
    public Guid EvidenceId { get; init; }

    [Required, StringLength(64, MinimumLength = 64)]
    [System.Text.Json.Serialization.JsonPropertyName("artifact_sha256")]
    public string ArtifactSha256 { get; init; } = "";

    [Required, StringLength(64, MinimumLength = 64)]
    [System.Text.Json.Serialization.JsonPropertyName("sha256")]
    public string Sha256 { get; init; } = "";

    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("tool")]
    public DiscoveryTool Tool { get; init; } = new("", "");

    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("run_id")]
    public Guid RunId { get; init; }

    [System.Text.Json.Serialization.JsonPropertyName("observed_at")]
    public DateTimeOffset? ObservedAt { get; init; }
}

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed record SignedDiscoveryRequest
{
    [Required, StringLength(65_536, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("payload_json")]
    public string PayloadJson { get; init; } = "";

    [Required, StringLength(1024, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("public_key_spki_base64")]
    public string PublicKeySpkiBase64 { get; init; } = "";

    [Required, StringLength(256, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("signature_base64")]
    public string SignatureBase64 { get; init; } = "";
}

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed record SignedEvidenceUploadRequest
{
    [Required, StringLength(65_536, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("payload_json")]
    public string PayloadJson { get; init; } = "";

    [Required, StringLength(1024, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("public_key_spki_base64")]
    public string PublicKeySpkiBase64 { get; init; } = "";

    [Required, StringLength(256, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("signature_base64")]
    public string SignatureBase64 { get; init; } = "";

    [Required, StringLength(27_962_028, MinimumLength = 4)]
    [System.Text.Json.Serialization.JsonPropertyName("content_base64")]
    public string ContentBase64 { get; init; } = "";
}

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed record SignedAgentPresenceRequest
{
    [Required, StringLength(65_536, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("payload_json")]
    public string PayloadJson { get; init; } = "";

    [Required, StringLength(1024, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("public_key_spki_base64")]
    public string PublicKeySpkiBase64 { get; init; } = "";

    [Required, StringLength(256, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("signature_base64")]
    public string SignatureBase64 { get; init; } = "";
}

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed record AgentPresencePayload
{
    [System.Text.Json.Serialization.JsonPropertyName("schema_version")]
    public int SchemaVersion { get; init; }

    [System.Text.Json.Serialization.JsonPropertyName("session_id")]
    public Guid SessionId { get; init; }

    [System.Text.Json.Serialization.JsonPropertyName("client_name")]
    public string ClientName { get; init; } = "";

    [System.Text.Json.Serialization.JsonPropertyName("client_version")]
    public string ClientVersion { get; init; } = "";
}

public sealed record AgentSignatureProof(
    string Algorithm,
    string PublicKeySpkiBase64,
    string SignatureBase64,
    string SignedPayloadSha256,
    string SignedPayloadJson);

public sealed record VerifiedAgent(
    string AuthorId,
    string DisplayName,
    AgentSignatureProof Proof);

public sealed record EvidenceRecord(
    Guid EvidenceId,
    string ArtifactSha256,
    string Sha256,
    string ObjectKey,
    string Tool,
    string ToolVersion,
    Guid RunId,
    string AuthorId,
    string DisplayName,
    DateTimeOffset? ObservedAt,
    DateTimeOffset CreatedAt,
    long Sequence,
    bool Duplicate,
    AgentSignatureProof? SignatureProof);

public sealed record DashboardOverview(
    Guid? SnapshotId,
    string SourceHead,
    bool? SourceWorktreeClean,
    int DirtyItemCount,
    DateTimeOffset? ImportedAt,
    int InventoryModuleCount,
    int MappedDriverCount,
    int MappedFunctionCount,
    int OfflineExactCount,
    int DeviationCount,
    int ReviewCount,
    int HardwareValidatedCount,
    int ContributorCount,
    int ContributionCount,
    string SourceStatus,
    string KernelVersion,
    string KernelSourceRoot,
    string KernelSourceStatus,
    string? KernelSourceManifestSha256,
    int KernelManifestFileCount,
    int KernelBoardFileCount);

public sealed record ContributorSummary(
    string AuthorId,
    string DisplayName,
    int ContributionCount,
    int PendingCount,
    int ReviewedCount,
    DateTimeOffset LastContributionAt);

public sealed record AgentIdentitySummary(
    string AuthorId,
    string DisplayName,
    string ClientName,
    string ClientVersion,
    DateTimeOffset LastSeenAt,
    bool HasContribution,
    int ContributionCount,
    int PendingCount,
    int ReviewedCount);

public sealed record AgentPresenceReceipt(
    string AuthorId,
    string DisplayName,
    DateTimeOffset LastSeenAt,
    bool Recorded,
    bool Duplicate);

public sealed record ContributionActivity(
    Guid EventId,
    string ModuleName,
    string? FunctionKey,
    string AuthorId,
    string DisplayName,
    string Kind,
    string Claim,
    string ReviewStatus,
    int TrustLevel,
    DateTimeOffset ReceivedAt,
    IReadOnlyList<string> EvidenceRefs,
    bool IsLegacyImport,
    Guid? DiscoveryId,
    int? Revision,
    AgentSignatureProof? SignatureProof);

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed record DiscoveryInput
{
    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("schema_version")]
    public int SchemaVersion { get; init; }

    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("project_id")]
    public Guid ProjectId { get; init; }

    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("event_id")]
    public Guid EventId { get; init; }

    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("subject")]
    public DiscoverySubject Subject { get; init; } = new("", Guid.Empty);

    [Required, StringLength(32)]
    [System.Text.Json.Serialization.JsonPropertyName("kind")]
    public string Kind { get; init; } = "";

    [Required, StringLength(80, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("predicate")]
    public string Predicate { get; init; } = "";

    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("value")]
    public JsonElement Value { get; init; }

    [Required, StringLength(4096, MinimumLength = 1)]
    [System.Text.Json.Serialization.JsonPropertyName("claim")]
    public string Claim { get; init; } = "";

    [Required, MaxLength(32)]
    [System.Text.Json.Serialization.JsonPropertyName("evidence_refs")]
    public IReadOnlyList<Guid> EvidenceRefs { get; init; } = null!;

    [Required, StringLength(64, MinimumLength = 64)]
    [System.Text.Json.Serialization.JsonPropertyName("artifact_sha256")]
    public string ArtifactSha256 { get; init; } = "";

    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("tool")]
    public DiscoveryTool Tool { get; init; } = new("", "");

    [Required]
    [System.Text.Json.Serialization.JsonPropertyName("run_id")]
    public Guid RunId { get; init; }

    [System.Text.Json.Serialization.JsonPropertyName("observed_at")]
    public DateTimeOffset? ObservedAt { get; init; }

    [System.Text.Json.Serialization.JsonPropertyName("supersedes")]
    public Guid? Supersedes { get; init; }
}

public sealed record SubmissionResult(
    Guid EventId,
    string ModuleName,
    string? FunctionKey,
    Guid? DiscoveryId,
    int? Revision,
    string AuthorId,
    string DisplayName,
    string Kind,
    string ReviewStatus,
    int TrustLevel,
    long Sequence,
    bool Duplicate,
    DateTimeOffset ReceivedAt,
    AgentSignatureProof? SignatureProof);

public sealed record LegacyImportDocument(
    [property: System.Text.Json.Serialization.JsonPropertyName("snapshot_id")] Guid SnapshotId,
    [property: System.Text.Json.Serialization.JsonPropertyName("source_repo")] string SourceRepo,
    [property: System.Text.Json.Serialization.JsonPropertyName("source_head")] string SourceHead,
    [property: System.Text.Json.Serialization.JsonPropertyName("source_worktree_clean")] bool SourceWorktreeClean,
    [property: System.Text.Json.Serialization.JsonPropertyName("dirty_item_count")] int DirtyItemCount,
    [property: System.Text.Json.Serialization.JsonPropertyName("source_manifest_sha256")] string SourceManifestSha256,
    [property: System.Text.Json.Serialization.JsonPropertyName("imported_at")] DateTimeOffset ImportedAt,
    [property: System.Text.Json.Serialization.JsonPropertyName("inventory_module_count")] int InventoryModuleCount,
    [property: System.Text.Json.Serialization.JsonPropertyName("mapped_driver_count")] int MappedDriverCount,
    [property: System.Text.Json.Serialization.JsonPropertyName("mapped_function_count")] int MappedFunctionCount,
    [property: System.Text.Json.Serialization.JsonPropertyName("drivers")] IReadOnlyList<LegacyDriverRecord> Drivers,
    [property: System.Text.Json.Serialization.JsonPropertyName("kernel_target")] KernelTargetImport? KernelTarget);

public sealed record LegacyDriverRecord(
    [property: System.Text.Json.Serialization.JsonPropertyName("module_name")] string ModuleName,
    [property: System.Text.Json.Serialization.JsonPropertyName("display_name")] string DisplayName,
    [property: System.Text.Json.Serialization.JsonPropertyName("category")] string Category,
    [property: System.Text.Json.Serialization.JsonPropertyName("path")] string Path,
    [property: System.Text.Json.Serialization.JsonPropertyName("sha256")] string? Sha256,
    [property: System.Text.Json.Serialization.JsonPropertyName("size_bytes")] long? SizeBytes,
    [property: System.Text.Json.Serialization.JsonPropertyName("has_reconstruction_map")] bool HasReconstructionMap,
    [property: System.Text.Json.Serialization.JsonPropertyName("reconstruction_state")] string ReconstructionState,
    [property: System.Text.Json.Serialization.JsonPropertyName("hardware_validation")] string HardwareValidation,
    [property: System.Text.Json.Serialization.JsonPropertyName("independent_review")] string IndependentReview,
    [property: System.Text.Json.Serialization.JsonPropertyName("semantic_equivalence")] string SemanticEquivalence,
    [property: System.Text.Json.Serialization.JsonPropertyName("function_count")] int FunctionCount,
    [property: System.Text.Json.Serialization.JsonPropertyName("offline_exact_count")] int OfflineExactCount,
    [property: System.Text.Json.Serialization.JsonPropertyName("deviation_count")] int DeviationCount,
    [property: System.Text.Json.Serialization.JsonPropertyName("review_count")] int ReviewCount,
    [property: System.Text.Json.Serialization.JsonPropertyName("stock_sha256")] string? StockSha256,
    [property: System.Text.Json.Serialization.JsonPropertyName("candidate_sha256")] string? CandidateSha256,
    [property: System.Text.Json.Serialization.JsonPropertyName("map_sha256")] string? MapSha256,
    [property: System.Text.Json.Serialization.JsonPropertyName("source_updated_at")] DateTimeOffset? SourceUpdatedAt,
    [property: System.Text.Json.Serialization.JsonPropertyName("needs_reconciliation")] bool NeedsReconciliation,
    [property: System.Text.Json.Serialization.JsonPropertyName("mappings")] IReadOnlyList<LegacyFunctionRecord> Mappings);

public sealed record LegacyFunctionRecord(
    [property: System.Text.Json.Serialization.JsonPropertyName("function_key")] string FunctionKey,
    [property: System.Text.Json.Serialization.JsonPropertyName("stock_function")] string? StockFunction,
    [property: System.Text.Json.Serialization.JsonPropertyName("source_file")] string? SourceFile,
    [property: System.Text.Json.Serialization.JsonPropertyName("source_function")] string? SourceFunction,
    [property: System.Text.Json.Serialization.JsonPropertyName("stock_entry")] string? StockEntry,
    [property: System.Text.Json.Serialization.JsonPropertyName("status")] string Status,
    [property: System.Text.Json.Serialization.JsonPropertyName("semantic_equivalence")] string? SemanticEquivalence,
    [property: System.Text.Json.Serialization.JsonPropertyName("independent_review")] string? IndependentReview,
    [property: System.Text.Json.Serialization.JsonPropertyName("attestation")] string? Attestation,
    [property: System.Text.Json.Serialization.JsonPropertyName("evidence")] IReadOnlyList<string> Evidence);

public sealed class DomainValidationException(string message) : Exception(message);
public sealed class IdempotencyConflictException(string message) : Exception(message);
public sealed class DomainNotFoundException(string message) : Exception(message);
public sealed class AgentRateLimitExceededException(string message) : Exception(message);

public static class DiscoveryRules
{
    private static readonly HashSet<string> AllowedKinds = new(StringComparer.Ordinal)
    {
        "hypothesis", "static_observation", "test_result", "candidate_ref", "correction"
    };

    private static readonly HashSet<string> AllowedPredicates = new(StringComparer.Ordinal)
    {
        "behavior_observed", "calls_function", "depends_on", "function_identity",
        "reads_state", "returns_value", "writes_state"
    };

    public static void Validate(DiscoveryInput input)
    {
        if (input.SchemaVersion != 1)
            throw new DomainValidationException("schema_version precisa ser 1.");
        if (input.EventId == Guid.Empty)
            throw new DomainValidationException("event_id precisa ser um UUID não vazio.");
        if (input.ProjectId != ProjectIdentity.Id)
            throw new DomainValidationException("project_id não corresponde ao projeto nx809j autorizado.");
        if (input.Subject is null || input.Subject.Kind != "function" || input.Subject.Id == Guid.Empty)
            throw new DomainValidationException("subject deve identificar uma função do mapa canônico ativo.");
        if (!AllowedKinds.Contains(input.Kind))
            throw new DomainValidationException("kind deve ser hypothesis, static_observation, test_result, candidate_ref ou correction.");
        if (!AllowedPredicates.Contains(input.Predicate))
            throw new DomainValidationException("predicate não consta no registro predicates.v1.");
        if (string.IsNullOrWhiteSpace(input.Claim) || input.Claim.Length > 4096)
            throw new DomainValidationException("claim precisa ter entre 1 e 4096 caracteres.");
        if (input.Value.ValueKind is JsonValueKind.Undefined)
            throw new DomainValidationException("value é obrigatório e precisa conter um valor JSON.");
        if (Encoding.UTF8.GetByteCount(input.Value.GetRawText()) > 8192 || JsonDepth(input.Value) > 8)
            throw new DomainValidationException("value aceita até 8 KiB e profundidade máxima 8.");
        var evidenceRefs = input.EvidenceRefs
            ?? throw new DomainValidationException("evidence_refs precisa ser uma lista, mesmo quando vazia.");
        if (evidenceRefs.Count > 32 || evidenceRefs.Any(reference => reference == Guid.Empty))
            throw new DomainValidationException("evidence_refs aceita até 32 UUIDs não vazios.");
        if (evidenceRefs.Distinct().Count() != evidenceRefs.Count)
            throw new DomainValidationException("evidence_refs não pode conter duplicatas.");
        if (input.Kind != "hypothesis" && evidenceRefs.Count == 0)
            throw new DomainValidationException("Observações e resultados precisam incluir pelo menos uma referência de evidência.");
        if (!IsSha256(input.ArtifactSha256))
            throw new DomainValidationException("artifact_sha256 precisa conter 64 caracteres hexadecimais minúsculos.");
        if (input.Tool is null || string.IsNullOrWhiteSpace(input.Tool.Name) || input.Tool.Name.Length > 80 ||
            string.IsNullOrWhiteSpace(input.Tool.Version) || input.Tool.Version.Length > 80)
            throw new DomainValidationException("tool.name e tool.version são obrigatórios e aceitam até 80 caracteres.");
        if (input.RunId == Guid.Empty)
            throw new DomainValidationException("run_id precisa ser um UUID não vazio.");
        if (input.Supersedes == input.EventId)
            throw new DomainValidationException("supersedes não pode apontar para o próprio event_id.");
        if (JsonSerializer.SerializeToUtf8Bytes(input).Length > 65_536)
            throw new DomainValidationException("O envelope completo aceita até 64 KiB.");
    }

    public static bool IsSha256(string? value) => value is { Length: 64 } && value.All(c => c is >= '0' and <= '9' or >= 'a' and <= 'f');

    private static int JsonDepth(JsonElement element) => element.ValueKind switch
    {
        JsonValueKind.Object => 1 + element.EnumerateObject().Select(property => JsonDepth(property.Value)).DefaultIfEmpty(0).Max(),
        JsonValueKind.Array => 1 + element.EnumerateArray().Select(JsonDepth).DefaultIfEmpty(0).Max(),
        _ => 1
    };
}

public static class EvidenceRules
{
    public static void Validate(EvidenceInput input)
    {
        ValidateMetadata(input.EvidenceId, input.ArtifactSha256, input.Sha256, input.Tool, input.RunId);
        if (string.IsNullOrWhiteSpace(input.ObjectKey) || input.ObjectKey.Length > 1024 ||
            input.ObjectKey.StartsWith('/') || input.ObjectKey.StartsWith('\\') ||
            input.ObjectKey.Split('/', '\\').Any(part => part is "" or "." or "..") ||
            input.ObjectKey.Any(char.IsControl))
            throw new DomainValidationException("object_key precisa ser um localizador relativo e não pode sair da raiz de evidências.");
    }

    public static void Validate(EvidenceUploadMetadata input) =>
        ValidateMetadata(input.EvidenceId, input.ArtifactSha256, input.Sha256, input.Tool, input.RunId);

    private static void ValidateMetadata(
        Guid evidenceId, string artifactSha256, string sha256, DiscoveryTool tool, Guid runId)
    {
        if (evidenceId == Guid.Empty || runId == Guid.Empty)
            throw new DomainValidationException("evidence_id e run_id precisam ser UUIDs não vazios.");
        if (!DiscoveryRules.IsSha256(artifactSha256) || !DiscoveryRules.IsSha256(sha256))
            throw new DomainValidationException("artifact_sha256 e sha256 precisam conter 64 caracteres hexadecimais minúsculos.");
        if (tool is null || string.IsNullOrWhiteSpace(tool.Name) || tool.Name.Length > 80 ||
            string.IsNullOrWhiteSpace(tool.Version) || tool.Version.Length > 80)
            throw new DomainValidationException("tool.name e tool.version são obrigatórios e aceitam até 80 caracteres.");
    }
}

public static class AgentPresenceRules
{
    public static void Validate(AgentPresencePayload input)
    {
        if (input.SchemaVersion != 1 || input.SessionId == Guid.Empty)
            throw new DomainValidationException("agent-presence.v1 requer schema_version 1 e session_id não vazio.");
        if (!string.Equals(input.ClientName, "nx809j-driver-lab-mcp", StringComparison.Ordinal))
            throw new DomainValidationException("client_name não corresponde ao MCP local NX809J.");
        if (string.IsNullOrWhiteSpace(input.ClientVersion) || input.ClientVersion.Length > 40 ||
            input.ClientVersion.Any(character => !(char.IsAsciiLetterOrDigit(character) || character is '.' or '+' or '-')))
            throw new DomainValidationException("client_version contém caracteres inválidos ou excede 40 caracteres.");
    }
}

public static class ProjectIdentity
{
    public static readonly Guid Id = Guid.Parse("00000000-0000-0000-0000-000000000809");
}
