using CommunityToolkit.Mvvm.Input;
using Moq;
using PartA.Core;
using PartA.Mobile.Interfaces;
using PartA.Mobile.ViewModels;

namespace PartA.Mobile.Tests;

public class CalcViewModelTests
{
    [Fact]
    public async Task RunCommand_Compress_Success()
    {
        // Arrange
        var rleMock = new Mock<IRle>();
        rleMock.Setup(x => x.Encode(It.IsAny<byte[]>())).Returns(new byte[] { 0x03, 0x41, 0x02, 0x42 });
        
        var messageServiceMock = new Mock<IMessageService>();
        var filePickerMock = new Mock<IFilePickerService>();
        var historyMock = new Mock<IHistoryStore>();
        
        var vm = new CalcViewModel(rleMock.Object, messageServiceMock.Object, filePickerMock.Object, historyMock.Object)
        {
            Input = "AAABB",
            SelectedMode = "Compress"
        };
        
        // Act
        await ((IAsyncRelayCommand)vm.RunCommand).ExecuteAsync(null);
        
        // Assert
        Assert.Equal(5, vm.OriginalSize);
        Assert.Equal(4, vm.CompressedSize);
        Assert.Equal("03 41 02 42", vm.Result);
        Assert.True(string.IsNullOrEmpty(vm.ErrorText));
        historyMock.Verify(x => x.Add(It.IsAny<HistoryItem>()), Times.Once);
    }
    
    [Fact]
    public async Task RunCommand_Decompress_Success()
    {
        // Arrange
        var rleMock = new Mock<IRle>();
        rleMock.Setup(x => x.Decode(It.IsAny<byte[]>())).Returns(new byte[] { 0x41, 0x41, 0x41, 0x42, 0x42 });
        
        var messageServiceMock = new Mock<IMessageService>();
        var filePickerMock = new Mock<IFilePickerService>();
        var historyMock = new Mock<IHistoryStore>();
        
        var vm = new CalcViewModel(rleMock.Object, messageServiceMock.Object, filePickerMock.Object, historyMock.Object)
        {
            Input = "03 41 02 42",
            SelectedMode = "Decompress"
        };
        
        // Act
        await ((IAsyncRelayCommand)vm.RunCommand).ExecuteAsync(null);
        
        // Assert
        Assert.Equal(4, vm.OriginalSize);
        Assert.Equal(5, vm.CompressedSize);
        Assert.Contains("41 41 41 42 42", vm.Result);
        Assert.True(string.IsNullOrEmpty(vm.ErrorText));
        historyMock.Verify(x => x.Add(It.IsAny<HistoryItem>()), Times.Once);
    }
    
    [Fact]
    public async Task RunCommand_InvalidHex_ShowsError()
    {
        // Arrange
        var rleMock = new Mock<IRle>();
        var messageServiceMock = new Mock<IMessageService>();
        var filePickerMock = new Mock<IFilePickerService>();
        var historyMock = new Mock<IHistoryStore>();
        
        var vm = new CalcViewModel(rleMock.Object, messageServiceMock.Object, filePickerMock.Object, historyMock.Object)
        {
            Input = "03 41 02",
            SelectedMode = "Decompress"
        };
        
        // Act
        await ((IAsyncRelayCommand)vm.RunCommand).ExecuteAsync(null);
        
        // Assert
        Assert.Equal("bad hex", vm.ErrorText);
        Assert.True(string.IsNullOrEmpty(vm.Result));
        historyMock.Verify(x => x.Add(It.IsAny<HistoryItem>()), Times.Never);
    }
}