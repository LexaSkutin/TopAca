using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using PartA.Core;
using PartA.Mobile.Interfaces;

namespace PartA.Mobile.ViewModels;

public partial class CalcViewModel : ObservableObject
{
    private readonly IRle _rle;
    private readonly IMessageService _messageService;
    private readonly IFilePickerService _filePicker;
    private readonly IHistoryStore _history;
    
    [ObservableProperty] 
    private string _input = string.Empty;
    
    [ObservableProperty] 
    private string _result = string.Empty;
    
    [ObservableProperty] 
    private string _errorText = string.Empty;
    
    [ObservableProperty] 
    private int _originalSize;
    
    [ObservableProperty] 
    private int _compressedSize;
    
    [ObservableProperty] 
    private bool _isBusy;
    
    [ObservableProperty] 
    private string _selectedMode = "Compress";
    
    public List<string> Modes { get; } = new() { "Compress", "Decompress" };
    
    public CalcViewModel(IRle rle, IMessageService messageService, IFilePickerService filePicker, IHistoryStore history)
    {
        _rle = rle;
        _messageService = messageService;
        _filePicker = filePicker;
        _history = history;
    }
    
    [RelayCommand]
    private async Task RunAsync()
    {
        if (IsBusy) return;
        
        try
        {
            IsBusy = true;
            ErrorText = string.Empty;
            
            byte[] inputBytes;
            
            if (SelectedMode == "Compress")
            {
                inputBytes = Encoding.UTF8.GetBytes(Input);
                var compressed = await Task.Run(() => _rle.Encode(inputBytes));
                
                OriginalSize = inputBytes.Length;
                CompressedSize = compressed.Length;
                Result = BitConverter.ToString(compressed).Replace("-", " ");
                
                _history.Add(new HistoryItem(DateTime.Now, "Compress", OriginalSize, CompressedSize));
            }
            else
            {
                inputBytes = HexStringToBytes(Input);
                var decompressed = await Task.Run(() => _rle.Decode(inputBytes));
                
                OriginalSize = inputBytes.Length;
                CompressedSize = decompressed.Length;
                Result = BitConverter.ToString(decompressed).Replace("-", " ");
                
                try
                {
                    var text = Encoding.UTF8.GetString(decompressed);
                    Result += $"\n\nText:\n{text}";
                }
                catch {}
                
                _history.Add(new HistoryItem(DateTime.Now, "Decompress", OriginalSize, CompressedSize));
            }
        }
        catch (RleException ex)
        {
            ErrorText = ex.Message;
            Result = string.Empty;
        }
        catch (Exception ex)
        {
            await _messageService.ShowAsync("Error", ex.Message);
        }
        finally
        {
            IsBusy = false;
        }
    }
    
    [RelayCommand]
    private async Task SelectFileAsync()
    {
        try
        {
            var file = await _filePicker.PickAsync();
            if (file == null) return;
            
            using var stream = await file.OpenReadAsync();
            using var memoryStream = new MemoryStream();
            await stream.CopyToAsync(memoryStream);
            
            Input = BitConverter.ToString(memoryStream.ToArray()).Replace("-", " ");
        }
        catch (Exception ex)
        {
            await _messageService.ShowAsync("Error", ex.Message);
        }
    }
    
    private static byte[] HexStringToBytes(string hex)
    {
        hex = hex.Replace(" ", "").Replace("\n", "").Replace("\r", "");
        
        if (hex.Length % 2 != 0)
            throw new FormatException("bad hex");
        
        var bytes = new byte[hex.Length / 2];
        
        for (var i = 0; i < bytes.Length; i++)
        {
            var byteStr = hex.Substring(i * 2, 2);
            
            if (!byte.TryParse(byteStr, NumberStyles.HexNumber, null, out bytes[i]))
                throw new FormatException("bad hex");
        }
        
        return bytes;
    }
}