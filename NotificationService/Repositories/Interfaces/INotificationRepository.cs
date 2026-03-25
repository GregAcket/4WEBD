using Models.Entities;

namespace Repositories.Interfaces;

public interface INotificationRepository
{
    Task AddAsync(Notification notification);
    Task<IEnumerable<Notification>> GetByOrderIdAsync(Guid orderId);
    Task<IEnumerable<Notification>> GetByEmailAsync(string email);
}
