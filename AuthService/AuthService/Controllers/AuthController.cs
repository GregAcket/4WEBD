using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.RateLimiting;
using Microsoft.EntityFrameworkCore;
using Models.Const;
using Models.DTOs.AuthDtos;
using Services.Interfaces;

namespace _4CITE.Controllers
{
    [Route("api/[controller]/[action]")]
    [ApiController]
    public class AuthController(
    IAuthService authService,
    ILogger<AuthController> logger
    ) : ControllerBase
    {

        /// <summary>
        /// Register a new user
        /// </summary>
        [ProducesResponseType(201)]
        [ProducesResponseType(400)]
        [ProducesResponseType(409)]
        [ProducesResponseType(500)]
        [ProducesResponseType(502)]
        [HttpPost]

        public async Task<IActionResult> Register([FromBody] RegisterDto authRequestDto)
        {
            try
            {
                var result = await authService.RegisterAsync(authRequestDto.Email, authRequestDto.Password, authRequestDto.FirstName, authRequestDto.LastName);

                if (!result.Success)
                    return BadRequest(new { result.Error });

                return Created(string.Empty, result);
            }
            catch (DbUpdateException e)
            {
                logger.LogWarning(e, Messages.CONFLICT);
                return Conflict(new { error = Messages.CONFLICT });
            }
            catch (Exception e)
            {
                logger.LogError(e, Messages.ERROR, e.GetType().Name, e.Message);
                return Problem(Messages.INTERNAL_ERROR);
            }
        }

        /// <summary>
        /// Classic Login user
        /// </summary>
        [ProducesResponseType(200)]
        [ProducesResponseType(400)]
        [ProducesResponseType(401)]
        [ProducesResponseType(500)]
        [HttpPost]

        public async Task<ActionResult> Login([FromBody] LoginDto loginDto)
        {
            try
            {
                var result = await authService.LoginAsync(loginDto.Email, loginDto.Password);

                return Ok(result);

            }
            catch (UnauthorizedAccessException e)
            {
                logger.LogWarning(e, Messages.ERROR, e.GetType().Name, e.Message);
                return Unauthorized(e.Message);
            }
            catch (Exception e)
            {
                logger.LogError(e, Messages.ERROR, e.GetType().Name, e.Message);
                return Problem(Messages.INTERNAL_ERROR);
            }

        }

        /// <summary>
        /// Register a new Operator (Admin only)
        /// </summary>
        [Authorize(Roles = "Admin")]
        [ProducesResponseType(201)]
        [ProducesResponseType(400)]
        [ProducesResponseType(401)]
        [ProducesResponseType(409)]
        [ProducesResponseType(500)]
        [HttpPost]
        public async Task<IActionResult> RegisterOperator([FromBody] RegisterDto dto)
        {
            try
            {
                var result = await authService.RegisterWithRoleAsync(dto.Email, dto.Password, "Operator");
                if (!result.Success)
                    return BadRequest(new { result.Error });
                return Created(string.Empty, result);
            }
            catch (DbUpdateException e)
            {
                logger.LogWarning(e, Messages.CONFLICT);
                return Conflict(new { error = Messages.CONFLICT });
            }
            catch (Exception e)
            {
                logger.LogError(e, Messages.ERROR, e.GetType().Name, e.Message);
                return Problem(Messages.INTERNAL_ERROR);
            }
        }

        /// <summary>
        /// Register a new Admin (Admin only)
        /// </summary>
        [Authorize(Roles = "Admin")]
        [ProducesResponseType(201)]
        [ProducesResponseType(400)]
        [ProducesResponseType(401)]
        [ProducesResponseType(409)]
        [ProducesResponseType(500)]
        [HttpPost]
        public async Task<IActionResult> RegisterAdmin([FromBody] RegisterDto dto)
        {
            try
            {
                var result = await authService.RegisterWithRoleAsync(dto.Email, dto.Password, "Admin");
                if (!result.Success)
                    return BadRequest(new { result.Error });
                return Created(string.Empty, result);
            }
            catch (DbUpdateException e)
            {
                logger.LogWarning(e, Messages.CONFLICT);
                return Conflict(new { error = Messages.CONFLICT });
            }
            catch (Exception e)
            {
                logger.LogError(e, Messages.ERROR, e.GetType().Name, e.Message);
                return Problem(Messages.INTERNAL_ERROR);
            }
        }

        /// <summary>
        /// Logout user and revoke session and token
        /// </summary>
        [Authorize]
        [ProducesResponseType(200)]
        [ProducesResponseType(400)]
        [ProducesResponseType(401)]
        [ProducesResponseType(500)]
        [HttpPost]
        public async Task<IActionResult> Logout([FromBody] RefreshTokenRequestDto refreshTokenRequestDto)
        {
            try
            {
                if (!Guid.TryParse(refreshTokenRequestDto.SessionUid, out var sessionUid))
                    return BadRequest("Invalid session ID format");

                await authService.LogoutAsync(sessionUid);

                return Ok(new { message = "Logged out successfully" });
            }
            catch (Exception e)
            {
                logger.LogError(e, Messages.ERROR, e.GetType().Name, e.Message);
                return Problem(Messages.INTERNAL_ERROR);
            }
        }

        /// <summary>
        /// Refresh access token using session ID
        /// </summary>
        [ProducesResponseType(200)]
        [ProducesResponseType(401)]
        [ProducesResponseType(500)]
        [HttpPost]
        [EnableRateLimiting("Refresh")]
        public async Task<IActionResult> RefreshToken([FromBody] RefreshTokenRequestDto refreshTokenRequestDto)
        {
            try
            {
                if (!Guid.TryParse(refreshTokenRequestDto.SessionUid, out var sessionUid))
                    return BadRequest("Invalid session UID format");

                var ipAddress = HttpContext.Connection.RemoteIpAddress?.ToString();
                var result = await authService.RefreshTokenAsync(sessionUid, ipAddress);

                return Ok(result);
            }
            catch (UnauthorizedAccessException e)
            {
                logger.LogWarning(e, Messages.ERROR, e.GetType().Name, e.Message);
                return Unauthorized(e.Message);
            }
            catch (Exception e)
            {
                logger.LogError(e, Messages.ERROR, e.GetType().Name, e.Message);
                return Problem(Messages.INTERNAL_ERROR);
            }
        }


    }
}
