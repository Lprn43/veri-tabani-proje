namespace OtelRezervasyonAPI.Models;
public class Hotel
{
    public int Id { get; private set; }
    public string Name { get; set; } = "";
    public string City { get; set; } = "";
    public string Address { get; set; } = "";
    public int Stars { get; set; }
    private Hotel() { }
    public List<Room> Rooms { get; set; } = new();
    public List<RoomType> RoomTypes { get; set; } = new();
    public List<Staff> Staff { get; set; } = new();
    public List<ExtraService> ExtraServices { get; set; } = new();
}