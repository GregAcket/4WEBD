using Data;
using Microsoft.EntityFrameworkCore;
using Models.Entities;
using Repositories.Interfaces;

namespace Repositories.Repositories;

public class RefreshTokenSessionRepository(AuthContext authContext) : IRefreshTokenSessionRepository
{
    public async Task AddAsync(RefreshTokenSession session)
    {
        authContext.RefreshTokenSessions.Add(session);
        await authContext.SaveChangesAsync();
    }

    public async Task<RefreshTokenSession?> GetBySessionUidAsync(Guid sessionUid)
    {
        return await authContext.RefreshTokenSessions
            .FirstOrDefaultAsync(s => s.SessionUid == sessionUid);
    }

    public async Task UpdateAsync(RefreshTokenSession session)
    {
        authContext.RefreshTokenSessions.Update(session);
        await authContext.SaveChangesAsync();
    }

    public async Task DeleteAsync(RefreshTokenSession session)
    {
        authContext.RefreshTokenSessions.Remove(session);
        await authContext.SaveChangesAsync();
    }

    public async Task RevokeAllUserSessionsAsync(Guid userUid)
    {
        await authContext.RefreshTokenSessions
            .Where(s => s.UserUid == userUid)
            .ExecuteDeleteAsync();
    }
}
