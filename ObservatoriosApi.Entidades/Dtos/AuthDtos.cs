using System.ComponentModel.DataAnnotations;

namespace ObservatoriosApi.Entidades.Dtos;

public class LoginDto
{
    [Required, EmailAddress, MaxLength(150)]
    public string Correo { get; set; } = null!;
    [Required, MaxLength(72)]
    public string Clave { get; set; } = null!;
}

public class RegistroDto
{
    [Required, EmailAddress, MaxLength(150)]
    public string Correo { get; set; } = null!;
    [Required, MinLength(8), MaxLength(72)]
    public string Clave { get; set; } = null!;
}

public record TokenDto(string Token, DateTime Expira);
public record PerfilDto(string Correo, string Rol);
