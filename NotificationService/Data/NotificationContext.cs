using Microsoft.EntityFrameworkCore;
using Models.Entities;

namespace Data;

public class NotificationContext(DbContextOptions<NotificationContext> options) : DbContext(options)
{
    public DbSet<Notification> Notifications { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Notification>(entity =>
        {
            entity.HasKey(n => n.Uid);
            entity.HasIndex(n => n.OrderId);
            entity.HasIndex(n => n.RecipientEmail);
        });

        base.OnModelCreating(modelBuilder);
    }
}
