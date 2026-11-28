using Microsoft.AspNetCore.SignalR;

namespace Lab.Hub;

public sealed class KnowledgeHub : Microsoft.AspNetCore.SignalR.Hub
{
    public const string ProjectGroup = "project:nx809j";

    public Task Subscribe(string projectId)
    {
        if (!string.Equals(projectId, "nx809j", StringComparison.Ordinal))
            throw new HubException("Projeto não encontrado.");
        return Groups.AddToGroupAsync(Context.ConnectionId, ProjectGroup);
    }

    public Task Unsubscribe(string projectId)
    {
        if (!string.Equals(projectId, "nx809j", StringComparison.Ordinal))
            throw new HubException("Projeto não encontrado.");
        return Groups.RemoveFromGroupAsync(Context.ConnectionId, ProjectGroup);
    }
}
