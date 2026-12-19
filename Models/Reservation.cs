namespace OtelRezervasyonAPI.Models;
public class Reservation
{
    public int Id { get; private set; }
    public int GuestId { get; set; }
    public int RoomId { get; set; }
    public DateOnly CheckIn { get; set; }
    public DateOnly CheckOut { get; set; }
    public string Status { get; set; } = "Pending";
    public DateTime CreatedAt { get; private set; } = DateTime.UtcNow;
    private Reservation() { }
    public Guest Guest { get; set; } = null!;
    public Room Room { get; set; } = null!;
    public Stay? Stay { get; set; }
}