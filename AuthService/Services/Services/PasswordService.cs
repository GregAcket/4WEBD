using System.Security.Cryptography;
using Services.Interfaces;

namespace Services.Services;

public class PasswordService : IPasswordService

{
    public void CreatePassword(string password, out byte[] hash, out byte[] salt)
    {
        salt = RandomNumberGenerator.GetBytes(16);
        hash = Rfc2898DeriveBytes.Pbkdf2(
            password,
            salt,
            100000,
            HashAlgorithmName.SHA256,
            32
        );
    }

    public bool VerifyPassword(string password, byte[] hash, byte[] salt)
    {
        var newHash = Rfc2898DeriveBytes.Pbkdf2(
    password,
    salt,
    100000,
    HashAlgorithmName.SHA256,
    32
);

        return CryptographicOperations.FixedTimeEquals(newHash, hash);
    }
}
