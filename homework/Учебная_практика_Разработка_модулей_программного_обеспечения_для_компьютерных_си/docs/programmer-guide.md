# Programmer's Guide for RLE Module

## 1. Purpose and Application Conditions

The RLE module provides run-length encoding compression and decompression functionality. It's designed to be used as a core library with a MAUI frontend application.

## 2. Module Characteristics

### Public Interface

- `Rle.Encode(byte[])` - Compresses input data
- `Rle.Decode(byte[])` - Decompresses RLE-encoded data
- `Rle.DecodedSize(byte[])` - Gets decompressed size without actual decompression

### Error Conditions

- Throws `RleException` with messages:
  - "odd length" - Invalid RLE data (odd length)
  - "zero count" - Zero repeat count encountered
  - "data too big" - Input exceeds maximum allowed size

## 3. Usage Instructions

1. Reference `PartA.Core` in your project
2. Create an instance of `Rle` class
3. Call appropriate methods with input data

## 4. Input and Output Data

### Input

- For compression: any byte array
- For decompression: valid RLE-encoded data

### Output

- For compression: RLE-encoded byte array
- For decompression: original byte array

## 5. Messages

All error messages are provided through `RleException.Message` property.