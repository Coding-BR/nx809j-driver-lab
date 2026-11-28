using System.Security.Cryptography;
using Lab.Core;

namespace Lab.Persistence;

public sealed class EvidenceObjectStore(string rootPath)
{
    private readonly string root = Path.GetFullPath(rootPath);

    public async Task<string> StoreVerifiedAsync(
        Guid projectId,
        string expectedSha256,
        ReadOnlyMemory<byte> content,
        CancellationToken cancellationToken = default)
    {
        if (!DiscoveryRules.IsSha256(expectedSha256))
            throw new DomainValidationException("sha256 precisa conter 64 caracteres hexadecimais minúsculos.");
        if (content.Length is 0 or > AgentSignatureProtocol.MaximumEvidenceBytes)
            throw new DomainValidationException("O objeto de evidência precisa ter entre 1 byte e 20 MiB.");

        var actualHash = Convert.ToHexStringLower(SHA256.HashData(content.Span));
        if (!string.Equals(actualHash, expectedSha256, StringComparison.Ordinal))
            throw new DomainValidationException("O SHA-256 declarado não corresponde aos bytes recebidos pelo Hub.");

        var directory = Path.Combine(root, projectId.ToString("N"), "sha256");
        Directory.CreateDirectory(directory);
        var destination = Path.Combine(directory, actualHash);
        if (File.Exists(destination))
        {
            await VerifyStoredObjectAsync(destination, actualHash, cancellationToken);
            return BuildObjectKey(projectId, actualHash);
        }

        var temporary = Path.Combine(directory, $".{Guid.NewGuid():N}.upload");
        try
        {
            await using (var stream = new FileStream(
                temporary, FileMode.CreateNew, FileAccess.Write, FileShare.None,
                bufferSize: 64 * 1024, FileOptions.Asynchronous | FileOptions.WriteThrough))
            {
                await stream.WriteAsync(content, cancellationToken);
                await stream.FlushAsync(cancellationToken);
            }

            try
            {
                File.Move(temporary, destination, overwrite: false);
            }
            catch (IOException) when (File.Exists(destination))
            {
                await VerifyStoredObjectAsync(destination, actualHash, cancellationToken);
            }
        }
        finally
        {
            if (File.Exists(temporary))
                File.Delete(temporary);
        }

        return BuildObjectKey(projectId, actualHash);
    }

    private static async Task VerifyStoredObjectAsync(
        string path, string expectedSha256, CancellationToken cancellationToken)
    {
        await using var stream = new FileStream(
            path, FileMode.Open, FileAccess.Read, FileShare.Read,
            bufferSize: 64 * 1024, FileOptions.Asynchronous | FileOptions.SequentialScan);
        var actualHash = Convert.ToHexStringLower(await SHA256.HashDataAsync(stream, cancellationToken));
        if (!string.Equals(actualHash, expectedSha256, StringComparison.Ordinal))
            throw new InvalidDataException("O objeto existente no armazenamento imutável não confere com sua chave SHA-256.");
    }

    private static string BuildObjectKey(Guid projectId, string sha256) =>
        $"project/{projectId:D}/sha256/{sha256}";
}
