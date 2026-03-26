using Models.DTOs;
using Models.Entities;
using Repositories.Interfaces;
using Services.Interfaces;

namespace Services.Services;

public class UserService(IUserRepository userRepository, IStripeService stripeService) : IUserService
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

    public async Task<(bool Success, string? Error)> CreateAsync(CreateUserDto createUserDto)
    {
        var existing = await userRepository.GetByEmailAsync(createUserDto.Email);
        if (existing is not null)
            return (false, "A user with this email already exists.");

        if (!Enum.TryParse<UserRole>(createUserDto.Role, ignoreCase: true, out var role))
            role = UserRole.User;

        var stripeCustomerId = role == UserRole.User
            ? await stripeService.CreateCustomerAsync(createUserDto)
            : null;

        var user = new User
        {
            Uid = createUserDto.Uid,
            FirstName = createUserDto.FirstName,
            LastName = createUserDto.LastName,
            Email = createUserDto.Email,
            StripeUid = stripeCustomerId,
            Role = role,
            CreatedAt = DateTime.UtcNow
        };

        await userRepository.AddAsync(user);
        return (true, null);
    }

    public async Task<(bool Found, bool Success)> UpdateAsync(Guid uid, UpdateUserDto dto)
    {
        var user = await userRepository.GetByUidAsync(uid);
        if (user is null)
            return (false, false);

        if (dto.FirstName is not null) user.FirstName = dto.FirstName;
        if (dto.LastName is not null) user.LastName = dto.LastName;
        if (dto.StripeUid is not null) user.StripeUid = dto.StripeUid;
        user.UpdatedAt = DateTime.UtcNow;

        await userRepository.UpdateAsync(user);
        return (true, true);
    }

    public async Task<bool> ChangeRoleAsync(Guid uid, string role)
    {
        if (!Enum.TryParse<UserRole>(role, ignoreCase: true, out var userRole))
            return false;

        var user = await userRepository.GetByUidAsync(uid);
        if (user is null)
            return false;

        user.Role = userRole;
        user.UpdatedAt = DateTime.UtcNow;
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
        FirstName = user.FirstName,
        LastName = user.LastName,
        StripeUid = user.StripeUid,
        Role = user.Role.ToString(),
        CreatedAt = user.CreatedAt,
        UpdatedAt = user.UpdatedAt
    };
}
