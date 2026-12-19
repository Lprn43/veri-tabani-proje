namespace OtelRezervasyonAPI.Models;
public class Stay
{
    public int Id { get; private set; }
    public int ReservationId { get; set; }
    public DateOnly? ActualCheckIn { get; set; }
    public DateOnly? ActualCheckOut { get; set; }
    public int ProcessedByStaffId { get; set; }
    private Stay() { }
    public Reservation Reservation { get; set; } = null!;
    public Staff ProcessedByStaff { get; set; } = null!;
    public List<StayService> Services { get; set; } = new();
    public List<Payment> Payments { get; set; } = new();
}