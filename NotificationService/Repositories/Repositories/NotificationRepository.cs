using Data;
using Microsoft.EntityFrameworkCore;
using Models.Entities;
using Repositories.Interfaces;

namespace Repositories.Repositories;

public class NotificationRepository(NotificationContext context) : INotificationRepository
{
    public async Task AddAsync(Notification notification)
    {
        context.Notifications.Add(notification);
        await context.SaveChangesAsync();
    }

    public async Task<IEnumerable<Notification>> GetByOrderIdAsync(Guid orderId)
        => await context.Notifications.Where(n => n.OrderId == orderId).ToListAsync();

    public async Task<IEnumerable<Notification>> GetByEmailAsync(string email)
        => await context.Notifications.Where(n => n.RecipientEmail == email).ToListAsync();
}
