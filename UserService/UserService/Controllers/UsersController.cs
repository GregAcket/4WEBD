using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Models.Const;
using Models.DTOs;
using Services.Interfaces;

namespace UserService.Controllers;

[Route("api/[controller]")]
[ApiController]
[Authorize]
public class UsersController(
    IUserService userService,
    ILogger<UsersController> logger) : ControllerBase
{
    /// <summary>
    /// Create a user profile (called internally by AuthService after registration)
    /// </summary>
    [HttpPost]
    [AllowAnonymous]
    [ProducesResponseType(typeof(UserDto), 201)]
    [ProducesResponseType(409)]
    [ProducesResponseType(400)]
    public async Task<IActionResult> Create([FromBody] CreateUserDto dto)
    {
        try
        {
            var (success, error) = await userService.CreateAsync(dto);
            if (!success)
                return Conflict(error);

            var created = await userService.GetByUidAsync(dto.Uid);
            return CreatedAtAction(nameof(GetByUid), new { uid = dto.Uid }, created);
        }
        catch (Exception e)
        {
            logger.LogError(e, Messages.ERROR, e.GetType().Name, e.Message);
            return Problem(Messages.INTERNAL_ERROR);
        }
    }

    /// <summary>
    /// Get all users (admin only)
    /// </summary>
    [HttpGet]
    [Authorize(Roles = "Admin")]
    [ProducesResponseType(typeof(IEnumerable<UserDto>), 200)]
    [ProducesResponseType(401)]
    [ProducesResponseType(403)]
    public async Task<IActionResult> GetAll()
    {
        var users = await userService.GetAllAsync();
        return Ok(users);
    }

    /// <summary>
    /// Get a user by UID (admin or own user)
    /// </summary>
    [HttpGet("{uid:guid}")]
    [ProducesResponseType(typeof(UserDto), 200)]
    [ProducesResponseType(401)]
    [ProducesResponseType(403)]
    [ProducesResponseType(404)]
    public async Task<IActionResult> GetByUid(Guid uid)
    {
        var requestorUid = User.FindFirst("sub")?.Value;
        var requestorRole = User.FindFirst(System.Security.Claims.ClaimTypes.Role)?.Value;

        if (requestorRole != "Admin" && requestorUid != uid.ToString())
            return Forbid();

        var user = await userService.GetByUidAsync(uid);
        return user is null ? NotFound() : Ok(user);
    }

    /// <summary>
    /// Update user profile fields (own user or admin)
    /// </summary>
    [HttpPatch("{uid:guid}")]
    [ProducesResponseType(typeof(UserDto), 200)]
    [ProducesResponseType(400)]
    [ProducesResponseType(401)]
    [ProducesResponseType(403)]
    [ProducesResponseType(404)]
    public async Task<IActionResult> Update(Guid uid, [FromBody] UpdateUserDto dto)
    {
        try
        {
            var requestorUid = User.FindFirst("sub")?.Value;

            if (requestorUid != uid.ToString())
                return Forbid();

            var (found, success) = await userService.UpdateAsync(uid, dto);
            if (!found)
                return NotFound();

            var updated = await userService.GetByUidAsync(uid);
            return Ok(updated);
        }
        catch (Exception e)
        {
            logger.LogError(e, Messages.ERROR, e.GetType().Name, e.Message);
            return Problem(Messages.INTERNAL_ERROR);
        }
    }

    /// <summary>
    /// Change a user's role (admin only)
    /// </summary>
    [HttpPatch("{uid:guid}/role")]
    [Authorize]
    [ProducesResponseType(204)]
    [ProducesResponseType(400)]
    [ProducesResponseType(401)]
    [ProducesResponseType(403)]
    [ProducesResponseType(404)]
    public async Task<IActionResult> ChangeRole(Guid uid, [FromBody] ChangeRoleDto dto)
    {
        try
        {
            var success = await userService.ChangeRoleAsync(uid, dto.Role);
            if (!success)
                return NotFound(Messages.USER_NOT_FOUND);

            return NoContent();
        }
        catch (Exception e)
        {
            logger.LogError(e, Messages.ERROR, e.GetType().Name, e.Message);
            return Problem(Messages.INTERNAL_ERROR);
        }
    }

    /// <summary>
    /// Get Stripe customer ID for a user (internal use by AuthService)
    /// </summary>
    [HttpGet("{uid:guid}/stripe")]
    [AllowAnonymous]
    [ProducesResponseType(200)]
    [ProducesResponseType(404)]
    public async Task<IActionResult> GetStripeUid(Guid uid)
    {
        var user = await userService.GetByUidAsync(uid);
        if (user is null) return NotFound();
        return Ok(new { stripeUid = user.StripeUid });
    }

    /// <summary>
    /// Get role for a user (internal use by AuthService)
    /// </summary>
    [HttpGet("{uid:guid}/role")]
    [AllowAnonymous]
    [ProducesResponseType(200)]
    [ProducesResponseType(404)]
    public async Task<IActionResult> GetRole(Guid uid)
    {
        var user = await userService.GetByUidAsync(uid);
        if (user is null) return NotFound();
        return Ok(new { role = user.Role });
    }

    /// <summary>
    /// Delete a user (admin only)
    /// </summary>
    [HttpDelete("{uid:guid}")]
    [Authorize(Roles = "Admin")]
    [ProducesResponseType(204)]
    [ProducesResponseType(401)]
    [ProducesResponseType(403)]
    [ProducesResponseType(404)]
    public async Task<IActionResult> Delete(Guid uid)
    {
        try
        {
            var success = await userService.DeleteAsync(uid);
            return success ? NoContent() : NotFound();
        }
        catch (Exception e)
        {
            logger.LogError(e, Messages.ERROR, e.GetType().Name, e.Message);
            return Problem(Messages.INTERNAL_ERROR);
        }
    }
}
