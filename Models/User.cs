namespace OtelRezervasyonAPI.Models;
public class User
{
    public int Id { get; private set; }
    public string Username { get; set; } = "";
    public string PasswordHash { get; set; } = "";
    public string Role { get; set; } = "";
    public int? GuestId { get; set; }
    public int? StaffId { get; set; }
    private User() { }
    public Guest? Guest { get; set; }
    public Staff? Staff { get; set; }
}