namespace OtelRezervasyonAPI.Models;
public class OperationLog
{
    public int Id { get; private set; }
    public DateTime Timestamp { get; private set; } = DateTime.UtcNow;
    public string TableName { get; set; } = "";
    public int RecordId { get; set; }
    private OperationLog() { }
}