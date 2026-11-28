using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace Lab.Core;

public static class AgentSignatureProtocol
{
    public const string Algorithm = "ECDSA-P256-SHA256-DER";
    public const int MaximumPayloadBytes = 65_536;
    public const int MaximumEvidenceBytes = 20 * 1024 * 1024;

    private static readonly UTF8Encoding StrictUtf8 = new(false, true);
    private static readonly JsonSerializerOptions PayloadOptions = new()
    {
        PropertyNameCaseInsensitive = false,
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
        MaxDepth = 16
    };

    public static string SignPayload(ECDsa key, string payloadJson, string purpose)
    {
        ArgumentNullException.ThrowIfNull(key);
        ArgumentException.ThrowIfNullOrWhiteSpace(purpose);
        if (payloadJson is null)
            throw new DomainValidationException("payload_json é obrigatório.");
        byte[] payload;
        try
        {
            payload = StrictUtf8.GetBytes(payloadJson);
        }
        catch (EncoderFallbackException)
        {
            throw new DomainValidationException("payload_json precisa ser texto UTF-8 válido.");
        }
        if (payload.Length is 0 or > MaximumPayloadBytes)
            throw new DomainValidationException("payload_json deve ter entre 1 byte e 64 KiB em UTF-8.");
        if (HasUtf8Bom(payload))
            throw new DomainValidationException("payload_json não pode começar com BOM UTF-8.");
        var prefix = StrictUtf8.GetBytes($"NX809J-DRIVER-LAB\0{purpose}\0");
        var signedMessage = new byte[prefix.Length + payload.Length];
        prefix.CopyTo(signedMessage, 0);
        payload.CopyTo(signedMessage, prefix.Length);
        return Convert.ToBase64String(key.SignData(
            signedMessage, HashAlgorithmName.SHA256, DSASignatureFormat.Rfc3279DerSequence));
    }

    public static string GetKeyFingerprint(ECDsa key)
    {
        ArgumentNullException.ThrowIfNull(key);
        return Convert.ToHexStringLower(SHA256.HashData(key.ExportSubjectPublicKeyInfo()));
    }

    public static VerifiedAgent Verify(
        string payloadJson,
        string publicKeySpkiBase64,
        string signatureBase64,
        string purpose)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(purpose);
        if (payloadJson is null)
            throw new DomainValidationException("payload_json é obrigatório.");
        byte[] payload;
        byte[] publicKeyBytes;
        byte[] signatureBytes;
        try
        {
            payload = StrictUtf8.GetBytes(payloadJson);
            publicKeyBytes = DecodeCanonicalBase64(publicKeySpkiBase64, 1024, "public_key_spki_base64");
            signatureBytes = DecodeCanonicalBase64(signatureBase64, 256, "signature_base64");
        }
        catch (EncoderFallbackException)
        {
            throw new DomainValidationException("payload_json precisa ser texto UTF-8 válido.");
        }

        if (payload.Length is 0 or > MaximumPayloadBytes)
            throw new DomainValidationException("payload_json deve ter entre 1 byte e 64 KiB em UTF-8.");
        if (HasUtf8Bom(payload))
            throw new DomainValidationException("payload_json não pode começar com BOM UTF-8.");

        try
        {
            using var key = ECDsa.Create();
            key.ImportSubjectPublicKeyInfo(publicKeyBytes, out var bytesRead);
            if (bytesRead != publicKeyBytes.Length)
                throw new DomainValidationException("A chave pública contém bytes excedentes.");

            var parameters = key.ExportParameters(false);
            if (!string.Equals(parameters.Curve.Oid.Value, "1.2.840.10045.3.1.7", StringComparison.Ordinal))
                throw new DomainValidationException("A chave precisa usar a curva P-256.");

            var canonicalPublicKey = key.ExportSubjectPublicKeyInfo();
            if (!canonicalPublicKey.AsSpan().SequenceEqual(publicKeyBytes))
                throw new DomainValidationException("A chave pública precisa estar no formato DER SubjectPublicKeyInfo canônico.");

            var prefix = StrictUtf8.GetBytes($"NX809J-DRIVER-LAB\0{purpose}\0");
            var signedMessage = new byte[prefix.Length + payload.Length];
            prefix.CopyTo(signedMessage, 0);
            payload.CopyTo(signedMessage, prefix.Length);

            if (!key.VerifyData(signedMessage, signatureBytes, HashAlgorithmName.SHA256, DSASignatureFormat.Rfc3279DerSequence))
                throw new UnauthorizedAccessException("A assinatura do agente não confere com payload_json.");

            var fingerprint = Convert.ToHexStringLower(SHA256.HashData(canonicalPublicKey));
            var proof = new AgentSignatureProof(
                Algorithm,
                Convert.ToBase64String(canonicalPublicKey),
                Convert.ToBase64String(signatureBytes),
                Convert.ToHexStringLower(SHA256.HashData(payload)),
                payloadJson);
            return new VerifiedAgent($"key:{fingerprint}", $"agent-{fingerprint[..12]}", proof);
        }
        catch (Exception exception) when (exception is CryptographicException or ArgumentException)
        {
            throw new DomainValidationException("A chave pública ou a assinatura criptográfica é inválida.");
        }
    }

    public static T ParsePayload<T>(string payloadJson) where T : class
    {
        if (payloadJson is null)
            throw new DomainValidationException("payload_json é obrigatório.");
        byte[] payload;
        try
        {
            payload = StrictUtf8.GetBytes(payloadJson);
        }
        catch (EncoderFallbackException)
        {
            throw new DomainValidationException("payload_json precisa ser texto UTF-8 válido.");
        }

        try
        {
            using var document = JsonDocument.Parse(payload, new JsonDocumentOptions
            {
                AllowTrailingCommas = false,
                CommentHandling = JsonCommentHandling.Disallow,
                MaxDepth = 16
            });
            if (document.RootElement.ValueKind != JsonValueKind.Object)
                throw new DomainValidationException("payload_json precisa conter um objeto JSON.");
            RejectDuplicateProperties(document.RootElement);
            return document.RootElement.Deserialize<T>(PayloadOptions)
                ?? throw new DomainValidationException("payload_json está vazio.");
        }
        catch (JsonException exception)
        {
            throw new DomainValidationException($"payload_json inválido: {exception.Message}");
        }
    }

    public static byte[] DecodeEvidence(string contentBase64)
    {
        if (contentBase64 is null)
            throw new DomainValidationException("content_base64 é obrigatório.");
        var maxEncodedLength = 4 * ((MaximumEvidenceBytes + 2) / 3);
        if (contentBase64.Length is 0 || contentBase64.Length > maxEncodedLength)
            throw new DomainValidationException("A evidência precisa ter no máximo 20 MiB antes da codificação Base64.");

        var content = DecodeCanonicalBase64(contentBase64, maxEncodedLength, "content_base64");
        if (content.Length is 0 or > MaximumEvidenceBytes)
            throw new DomainValidationException("A evidência precisa ter entre 1 byte e 20 MiB.");
        return content;
    }

    private static byte[] DecodeCanonicalBase64(string value, int maximumLength, string field)
    {
        if (string.IsNullOrWhiteSpace(value) || value.Length > maximumLength)
            throw new DomainValidationException($"{field} está ausente ou excede o limite permitido.");

        try
        {
            var decoded = Convert.FromBase64String(value);
            if (!string.Equals(Convert.ToBase64String(decoded), value, StringComparison.Ordinal))
                throw new DomainValidationException($"{field} precisa usar Base64 canônico.");
            return decoded;
        }
        catch (FormatException)
        {
            throw new DomainValidationException($"{field} não contém Base64 válido.");
        }
    }

    private static bool HasUtf8Bom(ReadOnlySpan<byte> payload) =>
        payload.Length >= 3 && payload[0] == 0xEF && payload[1] == 0xBB && payload[2] == 0xBF;

    private static void RejectDuplicateProperties(JsonElement element)
    {
        if (element.ValueKind == JsonValueKind.Object)
        {
            var names = new HashSet<string>(StringComparer.Ordinal);
            foreach (var property in element.EnumerateObject())
            {
                if (!names.Add(property.Name))
                    throw new DomainValidationException($"payload_json contém a propriedade duplicada '{property.Name}'.");
                RejectDuplicateProperties(property.Value);
            }
        }
        else if (element.ValueKind == JsonValueKind.Array)
        {
            foreach (var item in element.EnumerateArray())
                RejectDuplicateProperties(item);
        }
    }
}
