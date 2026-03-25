using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Models.Const;
using Models.DTOs.UserDtos;
using Services.Interfaces;

namespace AuthService.Controllers;

[Route("api/[controller]")]
[ApiController]
[Authorize]
public class UsersController(
    IUserService userService,
    ILogger<UsersController> logger) : ControllerBase
{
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
    /// Change a user's role (admin only)
    /// </summary>
    [HttpPatch("{uid:guid}/role")]
    [Authorize(Roles = "Admin")]
    [ProducesResponseType(204)]
    [ProducesResponseType(400)]
    [ProducesResponseType(401)]
    [ProducesResponseType(403)]
    [ProducesResponseType(404)]
    public async Task<IActionResult> ChangeRole(Guid uid, [FromBody] ChangeRoleDto dto)
    {
        var success = await userService.ChangeRoleAsync(uid, dto.Role);
        if (!success)
            return NotFound();

        return NoContent();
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
