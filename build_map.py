#!/usr/bin/env python3
'''
build_map.py: Constructs EarthBound map data in the "new" map format.

cooprocks123e, 2025

Licensed under the Boost Software License 1.0 - see LICENSE-BSL-1.0.txt
for the full body text of the license.
'''

def buildMapDataVanilla(dataIn: 'list[list[int]]') -> 'list[bytearray]':
    '''Unused, only here for reference.'''
    for row in dataIn:
        assert len(row) == 256
    chunkData: 'list[bytearray]' = [bytearray() for _ in range(10)]
    for y in range(0, len(dataIn), 8):
        for x in range(256):
            a = dataIn[y + 0][x]
            b = dataIn[y + 1][x]
            c = dataIn[y + 2][x]
            d = dataIn[y + 3][x]
            e = dataIn[y + 4][x]
            f = dataIn[y + 5][x]
            g = dataIn[y + 6][x]
            h = dataIn[y + 7][x]
            chunkData[0].append(a & 0xFF)
            chunkData[1].append(b & 0xFF)
            chunkData[2].append(c & 0xFF)
            chunkData[3].append(d & 0xFF)
            chunkData[4].append(e & 0xFF)
            chunkData[5].append(f & 0xFF)
            chunkData[6].append(g & 0xFF)
            chunkData[7].append(h & 0xFF)
            c8 = (((a >> 8) & 3) << 0 |
                  ((b >> 8) & 3) << 2 |
                  ((c >> 8) & 3) << 4 |
                  ((d >> 8) & 3) << 6)
            c9 = (((e >> 8) & 3) << 0 |
                  ((f >> 8) & 3) << 2 |
                  ((g >> 8) & 3) << 4 |
                  ((h >> 8) & 3) << 6)
            chunkData[8].append(c8)
            chunkData[9].append(c9)
    return chunkData

MAP_MAX_WIDTH = 4096
def buildMapDataNew(dataIn: 'list[list[int]]') -> 'tuple[list[bytearray], list[tuple[int, int]]]':
    mapWidth = len(dataIn[0])
    assert mapWidth <= MAP_MAX_WIDTH
    for row in dataIn:
        assert len(row) == mapWidth
    howManyRowsToPutBesideEachOther = MAP_MAX_WIDTH // mapWidth
    rowStride = MAP_MAX_WIDTH // howManyRowsToPutBesideEachOther
    assert mapWidth == rowStride, "Gaps in X direction not implemented"
    rowsPerBlock = 4 * howManyRowsToPutBesideEachOther
    assert len(dataIn) % rowsPerBlock == 0, "Gaps in Y direction not implemented"
    output: 'list[bytearray]' = []
    sectorRowIndex: 'list[tuple[int, int]]' = []
    for yAdvancesPerBlock in range(0, len(dataIn), rowsPerBlock):
        block = bytearray(0 for _ in range(5 * MAP_MAX_WIDTH))
        for rowBesideEachOtherCounter in range(howManyRowsToPutBesideEachOther):
            y = yAdvancesPerBlock + rowBesideEachOtherCounter * 4
            for x in range(mapWidth):
                a = dataIn[y + 0][x]
                b = dataIn[y + 1][x]
                c = dataIn[y + 2][x]
                d = dataIn[y + 3][x]
                block[0 * MAP_MAX_WIDTH + rowBesideEachOtherCounter * rowStride + x] = (a & 0xFF)
                block[1 * MAP_MAX_WIDTH + rowBesideEachOtherCounter * rowStride + x] = (b & 0xFF)
                block[2 * MAP_MAX_WIDTH + rowBesideEachOtherCounter * rowStride + x] = (c & 0xFF)
                block[3 * MAP_MAX_WIDTH + rowBesideEachOtherCounter * rowStride + x] = (d & 0xFF)
                extraBits = (((a >> 8) & 3) << 0 |
                                ((b >> 8) & 3) << 2 |
                                ((c >> 8) & 3) << 4 |
                                ((d >> 8) & 3) << 6)
                block[4 * MAP_MAX_WIDTH + rowBesideEachOtherCounter * rowStride + x] = (extraBits)
            sectorRowIndex.append((len(output), rowBesideEachOtherCounter * rowStride))
        output.append(block)
    return output, sectorRowIndex

BYTES_PER_LINE = 40
def main():
    mapData = []
    with open('map_tiles.map') as f:
        for line in f:
            line = line.strip()
            if not line:
                break
            row = [int(x, base=16) for x in line.split()]
            mapData.append(row)

    blockAddrs = {}
    blocks, sectorInfo = buildMapDataNew(mapData)
    blockPtr = 0xF80000
    for i, block in enumerate(blocks):
        if (len(block) + blockPtr - 1) & 0xff0000 != (blockPtr & 0xff0000):
            blockPtr = (blockPtr & 0xff0000) + 0x10000
        blockAddrs[i] = blockPtr
        blockPtr += len(block)
    
    ccsText = ['MapSectorRowStart:\n']
    for sectorBlock, sectorOffset in sectorInfo:
        sectorPtr = blockAddrs[sectorBlock] + sectorOffset
        ccsText.append(f'  long 0x{sectorPtr:06X}\n')
    for i, block in enumerate(blocks):
        ccsText.append('\n')
        blockPtr = blockAddrs[i]
        ccsText.append(f'// Block {i}\nROM[0x{blockPtr:02X}] = {{\n')
        for j in range(0, len(block), BYTES_PER_LINE):
            data = block[j:j+BYTES_PER_LINE]
            ccsText.append('  "[')
            ccsText.append(''.join(f'{x:02X}' for x in data))
            ccsText.append(']"\n')
        ccsText.append('}\n')
    with open('newmap_data.ccs', 'w') as f:
        f.write(''.join(ccsText))

if __name__ == '__main__':
    main()
