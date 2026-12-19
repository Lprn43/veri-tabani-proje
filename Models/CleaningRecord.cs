namespace OtelRezervasyonAPI.Models;
public class CleaningRecord
{
    public int Id { get; private set; }
    public int StaffId { get; set; }
    public int RoomId { get; set; }
    public DateOnly Date { get; set; }
    public string Status { get; set; } = "";
    private CleaningRecord() { }
    public Staff Staff { get; set; } = null!;
    public Room Room { get; set; } = null!;
}