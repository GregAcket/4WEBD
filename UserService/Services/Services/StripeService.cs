using Services.Interfaces;
using Stripe;

namespace Services.Services;

public class StripeService : IStripeService
{
    public async Task<string?> CreateCustomerAsync(string email)
    {
        var options = new CustomerCreateOptions
        {
            Email = email,
        };

        var service = new CustomerService();
        var customer = await service.CreateAsync(options);
        return customer.Id;
    }
}
