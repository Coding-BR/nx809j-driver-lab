namespace Lab.Core;

public sealed record ChangeEvent(long Sequence, string EventType, Guid ReferenceId, int? Revision, DateTimeOffset CreatedAt);
