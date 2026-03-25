using Models.DTOs.UserDtos;
using Models.Entities;
using Repositories.Interfaces;
using Services.Interfaces;

namespace Services.Services;

public class UserService(IUserRepository userRepository) : IUserService
{
    public async Task<UserDto?> GetByUidAsync(Guid uid)
    {
        var user = await userRepository.GetByUidAsync(uid);
        return user is null ? null : MapToDto(user);
    }

    public async Task<IEnumerable<UserDto>> GetAllAsync()
    {
        var users = await userRepository.GetAllAsync();
        return users.Select(MapToDto);
    }

    public async Task<bool> ChangeRoleAsync(Guid uid, string role)
    {
        if (!Enum.TryParse<UserRole>(role, ignoreCase: true, out var userRole))
            return false;

        var user = await userRepository.GetByUidAsync(uid);
        if (user is null)
            return false;

        user.Role = userRole;
        await userRepository.UpdateAsync(user);
        return true;
    }

    public async Task<bool> DeleteAsync(Guid uid)
    {
        var user = await userRepository.GetByUidAsync(uid);
        if (user is null)
            return false;

        await userRepository.DeleteAsync(user);
        return true;
    }

    private static UserDto MapToDto(User user) => new()
    {
        Uid = user.Uid,
        Email = user.Email,
        Role = user.Role.ToString(),
        CreationDate = user.CreationDate
    };
}
