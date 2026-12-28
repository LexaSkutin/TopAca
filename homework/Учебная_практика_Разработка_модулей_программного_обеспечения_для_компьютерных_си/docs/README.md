# RLE Compression Application

## Overview

This application provides a graphical interface for RLE (Run-Length Encoding) compression and decompression. It's built using .NET MAUI and connects to the `PartA.Core` library that implements the actual RLE algorithm.

## Features

- Compress text data using RLE algorithm
- Decompress previously compressed data (in hex format)
- View original and compressed sizes
- Select files for processing
- History of operations

## Requirements

- .NET 10.0 SDK
- MAUI workload installed (`dotnet workload install maui`)

## Building and Running

```bash
dotnet build PartA.Mobile -f net10.0-windows10.0.19041.0
dotnet build PartA.Mobile.Tests
dotnet test PartA.Mobile.Tests
```

## Documentation

See [programmer-guide.md](docs/programmer-guide.md) for detailed API documentation.