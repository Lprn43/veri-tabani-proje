namespace OtelRezervasyonAPI.Models;
public class Staff
{
    public int Id { get; private set; }
    public string FirstName { get; set; } = "";
    public string LastName { get; set; } = "";
    public string Role { get; set; } = "";
    public DateOnly HireDate { get; set; }
    public int HotelId { get; set; }
    private Staff() { }
    public Hotel Hotel { get; set; } = null!;
    public List<Stay> ProcessedStays { get; set; } = new();
    public List<CleaningRecord> CleaningRecords { get; set; } = new();
    public User? User { get; set; }
}