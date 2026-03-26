using Models.DTOs.AuthDtos;

namespace Services.Interfaces;

public interface IAuthService
{
    Task<RegisterResultDto> RegisterAsync(string email, string password, string? firstName = null, string? lastName = null);
    Task<RegisterResultDto> RegisterWithRoleAsync(string email, string password, string role);
    Task<TokenResponseDto> LoginAsync(string email, string password, string? deviceInfo = null, string? ipAddress = null);
    Task<TokenResponseDto> RefreshTokenAsync(Guid sessionUid, string? ipAddress = null);
    Task LogoutAsync(Guid sessionUid);
}
