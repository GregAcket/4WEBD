using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Security.Cryptography;
using System.Text;
using Microsoft.IdentityModel.Tokens;
using Models.Entities;
using Repositories.Interfaces;
using Services.Interfaces;

namespace Services.Services;

public class TokenService(IRefreshTokenSessionRepository sessionRepository) : ITokenService
{

    public Task<string> GenerateToken(Guid userUid, UserRole role, string? stripeCustomerId = null)
    {

        var jwtKey = Environment.GetEnvironmentVariable("JWT_KEY")
            ?? throw new InvalidOperationException("JWT_KEY environment variable is not set.");
        var jwtIssuer = Environment.GetEnvironmentVariable("JWT_ISSUER")
            ?? throw new InvalidOperationException("JWT_ISSUER environment variable is not set.");
        var jwtAudience = Environment.GetEnvironmentVariable("JWT_AUDIENCE")
            ?? throw new InvalidOperationException("JWT_AUDIENCE environment variable is not set.");
        var jwtExpiredSeconds = Environment.GetEnvironmentVariable("JWT_EXPIRESECONDS")
            ?? throw new InvalidOperationException("JWT_EXPIRESECONDS environment variable is not set.");

        var key = new SymmetricSecurityKey(
            Encoding.UTF8.GetBytes(jwtKey)
        );

        var signingCredentials = new SigningCredentials(key, SecurityAlgorithms.HmacSha256);

        var claims = new List<Claim>
        {
            new Claim(JwtRegisteredClaimNames.Jti, Guid.NewGuid().ToString()),
            new Claim(JwtRegisteredClaimNames.Iat, DateTimeOffset.UtcNow.ToUnixTimeSeconds().ToString(), ClaimValueTypes.Integer64),
            new Claim(JwtRegisteredClaimNames.Sub, userUid.ToString()),
            new Claim(ClaimTypes.Role, role.ToString())
        };

        if (!string.IsNullOrEmpty(stripeCustomerId))
            claims.Add(new Claim("stripe_customer_id", stripeCustomerId));

        var token = new JwtSecurityToken(
            issuer: jwtIssuer,
            audience: jwtAudience,
            claims: claims.ToArray(),
            expires: DateTime.UtcNow.AddSeconds(Convert.ToDouble(jwtExpiredSeconds)),
            signingCredentials: signingCredentials
        );

        return Task.FromResult(new JwtSecurityTokenHandler().WriteToken(token));
    }

    public string GenerateEmailToken()
    {
        return Convert.ToBase64String(RandomNumberGenerator.GetBytes(32))
            .Replace("+", "-")
            .Replace("/", "_")
            .Replace("=", "");
    }

    public string GenerateRefreshToken()
    {
        var randomNumber = new byte[64];
        using var rng = RandomNumberGenerator.Create();
        rng.GetBytes(randomNumber);
        return Convert.ToBase64String(randomNumber);
    }

    public async Task<RefreshTokenSession> CreateRefreshTokenSessionAsync(Guid userUid, string? deviceInfo = null, string? ipAddress = null)
    {
        var refreshToken = GenerateRefreshToken();

        var session = new RefreshTokenSession
        {
            SessionUid = Guid.NewGuid(),
            UserUid = userUid,
            RefreshToken = refreshToken,
            DeviceInfo = deviceInfo,
            IpAddress = ipAddress,
            CreatedAt = DateTime.UtcNow,
            LastUsedAt = DateTime.UtcNow,
            ExpiresAt = DateTime.UtcNow.AddDays(1),
            IsRevoked = false
        };

        await sessionRepository.AddAsync(session);
        return session;
    }

    public async Task<RefreshTokenSession?> ValidateSessionAsync(Guid sessionUid)
    {
        var session = await sessionRepository.GetBySessionUidAsync(sessionUid);

        if (session == null)
            return null;

        if (session.ExpiresAt <= DateTime.UtcNow || session.IsRevoked)
        {
            await sessionRepository.DeleteAsync(session);
            return null;
        }

        return session;
    }

    public async Task UpdateSessionAsync(RefreshTokenSession session)
    {
        await sessionRepository.UpdateAsync(session);
    }

    public async Task RevokeAllSessionsAsync(Guid userUid)
    {
        await sessionRepository.RevokeAllUserSessionsAsync(userUid);
    }

}
