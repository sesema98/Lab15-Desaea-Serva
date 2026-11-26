using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Text;
using Microsoft.EntityFrameworkCore;
using Microsoft.IdentityModel.Tokens;
using ObservatoriosApi.Datos.Repositorios;
using ObservatoriosApi.Entidades;
using ObservatoriosApi.Entidades.Dtos;

namespace ObservatoriosApi.Negocio.Servicios;

public class AuthServicio(IUsuarioRepositorio repo, JwtOpciones jwt) : IAuthServicio
{
    public async Task RegistrarAsync(RegistroDto dto)
    {
        var correo = dto.Correo.Trim().ToLowerInvariant();
        if (await repo.ObtenerPorCorreoAsync(correo) is not null)
            throw new ReglaNegocioException("Ya existe un usuario con ese correo.");
        if (Encoding.UTF8.GetByteCount(dto.Clave) > 72)
            throw new ReglaNegocioException("La clave no debe superar 72 bytes UTF-8.");
        await repo.AgregarAsync(new Usuario
        {
            Correo = correo,
            ClaveHash = BCrypt.Net.BCrypt.HashPassword(dto.Clave),
            Rol = "Visitante"
        });
        try { await repo.GuardarAsync(); }
        catch (DbUpdateException ex) when (ex.InnerException is Microsoft.Data.SqlClient.SqlException { Number: 2601 or 2627 }
            or Npgsql.PostgresException { SqlState: "23505" })
        {
            throw new ReglaNegocioException("Ya existe un usuario con ese correo.");
        }
    }

    public async Task<TokenDto?> LoginAsync(LoginDto dto)
    {
        var usuario = await repo.ObtenerPorCorreoAsync(dto.Correo.Trim().ToLowerInvariant());
        if (usuario is null || Encoding.UTF8.GetByteCount(dto.Clave) > 72 ||
            !BCrypt.Net.BCrypt.Verify(dto.Clave, usuario.ClaveHash)) return null;
        var expira = DateTime.UtcNow.AddMinutes(jwt.Minutos);
        var token = new JwtSecurityToken(
            issuer: jwt.Emisor, audience: jwt.Audiencia,
            claims: [new Claim(JwtRegisteredClaimNames.Sub, usuario.Id.ToString()),
                     new Claim(JwtRegisteredClaimNames.Email, usuario.Correo),
                     new Claim("role", usuario.Rol)],
            notBefore: DateTime.UtcNow, expires: expira,
            signingCredentials: new SigningCredentials(
                new SymmetricSecurityKey(Encoding.UTF8.GetBytes(jwt.Clave)), SecurityAlgorithms.HmacSha256));
        return new TokenDto(new JwtSecurityTokenHandler().WriteToken(token), expira);
    }
}
