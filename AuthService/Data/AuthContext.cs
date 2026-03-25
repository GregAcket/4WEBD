using Microsoft.EntityFrameworkCore;
using Models.Entities;

namespace Data;

public class AuthContext(DbContextOptions<AuthContext> options) : DbContext(options)
{
    public DbSet<User> Users { get; set; }
    public DbSet<RefreshTokenSession> RefreshTokenSessions { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {

        // RefreshTokenSession
        modelBuilder.Entity<RefreshTokenSession>(entity =>
        {
            entity.HasKey(s => s.SessionUid);

            entity.HasIndex(s => s.UserUid);

            entity.HasOne<User>()
                  .WithMany()
                  .HasForeignKey(s => s.UserUid)
                  .OnDelete(DeleteBehavior.Cascade);
        });

        base.OnModelCreating(modelBuilder);
    }

}
