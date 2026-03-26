using Models.DTOs;

namespace Services.Interfaces;

public interface IStripeService
{
    Task<string?> CreateCustomerAsync(CreateUserDto createUserDto);
}
