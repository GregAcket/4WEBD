using Models.Entities;

namespace Repositories.Interfaces;

public interface IRefreshTokenSessionRepository
{
    Task<RefreshTokenSession?> GetBySessionUidAsync(Guid sessionUid);
    Task AddAsync(RefreshTokenSession session);
    Task UpdateAsync(RefreshTokenSession session);
    Task DeleteAsync(RefreshTokenSession session);
    Task RevokeAllUserSessionsAsync(Guid userUid);
}
