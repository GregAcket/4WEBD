using Models.DTOs.UserDtos;

namespace Services.Interfaces;

public interface IUserService
{
    Task<UserDto?> GetByUidAsync(Guid uid);
    Task<IEnumerable<UserDto>> GetAllAsync();
    Task<bool> ChangeRoleAsync(Guid uid, string role);
    Task<bool> DeleteAsync(Guid uid);
}
