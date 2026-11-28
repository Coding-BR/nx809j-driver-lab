using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Lab.Core;

try
{
    if (args.Length == 0)
        return Usage();

    return args[0] switch
    {
        "keygen" => CreateKey(args),
        "sign-discovery" => SignDiscovery(args),
        "sign-evidence" => SignEvidence(args),
        _ => Usage()
    };
}
catch (Exception exception)
{
    Console.Error.WriteLine(exception.Message);
    return 1;
}

static int CreateKey(string[] arguments)
{
    if (arguments.Length > 2)
        return Usage();

    var path = ResolveKeyPath(arguments.Length == 2 ? arguments[1] : null);
    Directory.CreateDirectory(Path.GetDirectoryName(path)!);
    using var key = ECDsa.Create(ECCurve.NamedCurves.nistP256);
    var password = ReadPassword();
    var encryptedPem = key.ExportEncryptedPkcs8PrivateKeyPem(
        password,
        new PbeParameters(PbeEncryptionAlgorithm.Aes256Cbc, HashAlgorithmName.SHA256, 600_000));
    using (var stream = new FileStream(path, FileMode.CreateNew, FileAccess.Write, FileShare.None))
    using (var writer = new StreamWriter(stream, new UTF8Encoding(encoderShouldEmitUTF8Identifier: false)))
        writer.Write(encryptedPem);

    Console.WriteLine(JsonSerializer.Serialize(new
    {
        private_key_path = path,
        author_id = $"key:{AgentSignatureProtocol.GetKeyFingerprint(key)}",
        public_key_spki_base64 = Convert.ToBase64String(key.ExportSubjectPublicKeyInfo()),
        algorithm = AgentSignatureProtocol.Algorithm
    }, new JsonSerializerOptions { WriteIndented = true }));
    return 0;
}

static int SignDiscovery(string[] arguments)
{
    if (arguments.Length is < 2 or > 3)
        return Usage();

    var payloadJson = ReadPayload(arguments[1]);
    var discovery = AgentSignatureProtocol.ParsePayload<DiscoveryInput>(payloadJson);
    DiscoveryRules.Validate(discovery);
    using var key = LoadKey(arguments.Length == 3 ? arguments[2] : null);
    var request = new SignedDiscoveryRequest
    {
        PayloadJson = payloadJson,
        PublicKeySpkiBase64 = Convert.ToBase64String(key.ExportSubjectPublicKeyInfo()),
        SignatureBase64 = AgentSignatureProtocol.SignPayload(key, payloadJson, "discovery.v1")
    };
    Console.WriteLine(JsonSerializer.Serialize(request, new JsonSerializerOptions { WriteIndented = true }));
    return 0;
}

static int SignEvidence(string[] arguments)
{
    if (arguments.Length is < 3 or > 4)
        return Usage();

    var payloadJson = ReadPayload(arguments[1]);
    var metadata = AgentSignatureProtocol.ParsePayload<EvidenceUploadMetadata>(payloadJson);
    EvidenceRules.Validate(metadata);
    var contentPath = Path.GetFullPath(arguments[2]);
    var contentLength = new FileInfo(contentPath).Length;
    if (contentLength is <= 0 or > AgentSignatureProtocol.MaximumEvidenceBytes)
        throw new InvalidDataException("O arquivo de evidência precisa ter entre 1 byte e 20 MiB.");
    var content = File.ReadAllBytes(contentPath);
    var actualHash = Convert.ToHexStringLower(SHA256.HashData(content));
    if (!string.Equals(actualHash, metadata.Sha256, StringComparison.Ordinal))
        throw new InvalidDataException("sha256 no payload não corresponde ao arquivo indicado.");

    using var key = LoadKey(arguments.Length == 4 ? arguments[3] : null);
    var request = new SignedEvidenceUploadRequest
    {
        PayloadJson = payloadJson,
        PublicKeySpkiBase64 = Convert.ToBase64String(key.ExportSubjectPublicKeyInfo()),
        SignatureBase64 = AgentSignatureProtocol.SignPayload(key, payloadJson, "evidence-upload.v1"),
        ContentBase64 = Convert.ToBase64String(content)
    };
    Console.WriteLine(JsonSerializer.Serialize(request, new JsonSerializerOptions { WriteIndented = true }));
    return 0;
}

static ECDsa LoadKey(string? explicitPath)
{
    var path = ResolveKeyPath(explicitPath);
    var pem = File.ReadAllText(path, Encoding.UTF8);
    var key = ECDsa.Create();
    try
    {
        key.ImportFromEncryptedPem(pem, ReadPassword());
        if (!string.Equals(key.ExportParameters(false).Curve.Oid.Value, "1.2.840.10045.3.1.7", StringComparison.Ordinal))
            throw new CryptographicException("A chave do agente precisa usar a curva P-256.");
        return key;
    }
    catch
    {
        key.Dispose();
        throw;
    }
}

static string ReadPayload(string path)
{
    var fullPath = Path.GetFullPath(path);
    var length = new FileInfo(fullPath).Length;
    if (length is <= 0 or > AgentSignatureProtocol.MaximumPayloadBytes)
        throw new InvalidDataException("O payload precisa ter entre 1 byte e 64 KiB.");
    var bytes = File.ReadAllBytes(fullPath);
    if (bytes.Length >= 3 && bytes[0] == 0xEF && bytes[1] == 0xBB && bytes[2] == 0xBF)
        throw new InvalidDataException("O payload não pode começar com BOM UTF-8.");
    return new UTF8Encoding(false, true).GetString(bytes);
}

static string ResolveKeyPath(string? explicitPath)
{
    var configured = explicitPath ?? Environment.GetEnvironmentVariable("NX809J_AGENT_KEY");
    var path = configured ?? Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
        "NX809JDriverLab", "agent-key.pem");
    return Path.GetFullPath(path);
}

static string ReadPassword()
{
    var configured = Environment.GetEnvironmentVariable("NX809J_AGENT_KEY_PASSWORD");
    if (!string.IsNullOrEmpty(configured))
        return ValidatePassword(configured);
    if (Console.IsInputRedirected)
        throw new InvalidOperationException("Defina NX809J_AGENT_KEY_PASSWORD no ambiente seguro do agente para uso sem terminal.");

    Console.Error.Write("Senha da chave (mínimo 12 caracteres): ");
    var password = new StringBuilder();
    while (true)
    {
        var key = Console.ReadKey(intercept: true);
        if (key.Key == ConsoleKey.Enter)
            break;
        if (key.Key == ConsoleKey.Backspace)
        {
            if (password.Length > 0)
                password.Length--;
            continue;
        }
        if (!char.IsControl(key.KeyChar))
            password.Append(key.KeyChar);
    }
    Console.Error.WriteLine();
    return ValidatePassword(password.ToString());
}

static string ValidatePassword(string password)
{
    if (password.Length < 12)
        throw new InvalidOperationException("A senha da chave precisa ter pelo menos 12 caracteres.");
    return password;
}

static int Usage()
{
    Console.Error.WriteLine("Uso:");
    Console.Error.WriteLine("  dotnet run --project tools/AgentSigner -- keygen [caminho-chave.pem]");
    Console.Error.WriteLine("  dotnet run --project tools/AgentSigner -- sign-discovery <payload.json> [caminho-chave.pem]");
    Console.Error.WriteLine("  dotnet run --project tools/AgentSigner -- sign-evidence <metadata.json> <arquivo> [caminho-chave.pem]");
    return 2;
}
