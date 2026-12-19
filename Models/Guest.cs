namespace OtelRezervasyonAPI.Models;
public class Guest
{
    public int Id { get; private set; }
    public string FirstName { get; set; } = "";
    public string LastName { get; set; } = "";
    public string IdentityNumber { get; set; } = "";
    public string Phone { get; set; } = "";
    public string Email { get; set; } = "";
    public DateOnly BirthDate { get; set; }
    private Guest() { }
    public List<Reservation> Reservations { get; set; } = new();
    public User? User { get; set; }
}
