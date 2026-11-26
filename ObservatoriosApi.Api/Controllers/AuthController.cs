using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using ObservatoriosApi.Entidades.Dtos;
using ObservatoriosApi.Negocio;
using ObservatoriosApi.Negocio.Servicios;

namespace ObservatoriosApi.Api.Controllers;

[ApiController, Route("api/auth"), Authorize]
public class AuthController(IAuthServicio auth) : ControllerBase
{
    [HttpPost("registro"), AllowAnonymous]
    public async Task<IActionResult> Registro(RegistroDto dto)
    {
        try
        {
            await auth.RegistrarAsync(dto);
            return StatusCode(201, new { mensaje = "Registro correcto. Rol asignado: Visitante." });
        }
        catch (ReglaNegocioException ex) { return Conflict(new ProblemDetails { Status = 409, Detail = ex.Message }); }
    }

    [HttpPost("login"), AllowAnonymous]
    public async Task<ActionResult<TokenDto>> Login(LoginDto dto)
    {
        var token = await auth.LoginAsync(dto);
        return token is null ? Unauthorized(new { mensaje = "Credenciales inválidas." }) : Ok(token);
    }

    [HttpGet("perfil")]
    public ActionResult<PerfilDto> Perfil() => Ok(new PerfilDto(
        User.FindFirst("email")!.Value, User.FindFirst("role")!.Value));
}
