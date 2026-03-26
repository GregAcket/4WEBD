using Models.DTOs;

namespace Services.Interfaces;

public interface IUserService
{
    Task<UserDto?> GetByUidAsync(Guid uid);
    Task<IEnumerable<UserDto>> GetAllAsync();
    Task<(bool Success, string? Error)> CreateAsync(CreateUserDto createUserDto);
    Task<(bool Found, bool Success)> UpdateAsync(Guid uid, UpdateUserDto dto);
    Task<bool> ChangeRoleAsync(Guid uid, string role);
    Task<bool> DeleteAsync(Guid uid);
}
