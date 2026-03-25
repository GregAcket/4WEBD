namespace Services.Interfaces;

public interface IStripeService
{
    Task<string?> CreateCustomerAsync(string email);
}
