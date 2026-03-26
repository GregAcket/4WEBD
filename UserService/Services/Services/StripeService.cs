using Models.DTOs;
using Services.Interfaces;
using Stripe;

namespace Services.Services;

public class StripeService : IStripeService
{
    public async Task<string?> CreateCustomerAsync(CreateUserDto createUserDto)
    {
        var options = new CustomerCreateOptions
        {
            Name = createUserDto.FirstName + " " + createUserDto.LastName,
            Email = createUserDto.Email,
        };

        var service = new CustomerService();
        var customer = await service.CreateAsync(options);
        return customer.Id;
    }
}
