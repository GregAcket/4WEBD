using Models.Entities;

namespace Services.Interfaces;

public interface ITokenService
{
    Task<string> GenerateToken(Guid userUid, UserRole role, string? stripeCustomerId = null);

    string GenerateRefreshToken();

    /// <summary>
    /// Génère un token URL-safe pour les liens email (vérification, reset password, etc.)
    /// </summary>
    string GenerateEmailToken();

    /// <summary>
    /// Crée une nouvelle session de refresh token
    /// </summary>
    Task<RefreshTokenSession> CreateRefreshTokenSessionAsync(Guid userUid, string? deviceInfo = null, string? ipAddress = null);

    /// <summary>
    /// Valide une session et retourne la session associée
    /// </summary>
    Task<RefreshTokenSession?> ValidateSessionAsync(Guid sessionUid);

    /// <summary>
    /// Met à jour une session existante
    /// </summary>
    Task UpdateSessionAsync(RefreshTokenSession session);

    /// <summary>
    /// Révoque toutes les sessions actives d'un utilisateur
    /// </summary>
    Task RevokeAllSessionsAsync(Guid userUid);
}
