using Models.Entities;

namespace Repositories.Interfaces;

public interface IUserRepository
{
    Task<User?> GetByUidAsync(Guid uid);
    Task<User?> GetByEmailAsync(string email);
    Task<IEnumerable<User>> GetAllAsync();
    Task AddAsync(User user);
    Task UpdateAsync(User user);
    Task DeleteAsync(User user);
}
