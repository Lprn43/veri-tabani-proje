namespace OtelRezervasyonAPI.Models;
public class Room
{
    public int Id { get; private set; }
    public int RoomNumber { get; set; }
    public int Floor { get; set; }
    public string Status { get; set; } = "";
    public int HotelId { get; set; }
    public int RoomTypeId { get; set; }
    private Room() { }
    public Hotel Hotel { get; set; } = null!;
    public RoomType RoomType { get; set; } = null!;
    public List<Reservation> Reservations { get; set; } = new();
    public List<CleaningRecord> CleaningRecords { get; set; } = new();
}