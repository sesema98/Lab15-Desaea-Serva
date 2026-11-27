using System.Net;

// Render answers suspended services with HTTP 503 instead of closing the socket.
// Present an unavailable upstream as Bad Gateway while leaving auth/API errors intact.
public sealed class DownstreamUnavailableHandler : DelegatingHandler
{
    protected override async Task<HttpResponseMessage> SendAsync(
        HttpRequestMessage request, CancellationToken cancellationToken)
    {
        var response = await base.SendAsync(request, cancellationToken);
        if (response.StatusCode == HttpStatusCode.ServiceUnavailable)
        {
            response.StatusCode = HttpStatusCode.BadGateway;
            response.ReasonPhrase = "Bad Gateway";
            response.Headers.TryAddWithoutValidation("X-Lab15-Upstream-Status", "503");
        }
        return response;
    }
}
