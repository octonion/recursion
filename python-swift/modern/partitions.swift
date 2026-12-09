// A C-compatible, zero-copy interface to the recursive counting routine.
// The caller owns an array of `count` CInt values. The function restores all
// element values before returning; no native Swift Array is constructed.

@_cdecl("partitions")
public func partitions(
    _ cards: UnsafeMutablePointer<CInt>?,
    _ count: CInt,
    _ subtotal: CInt
) -> CInt {
    guard let cards = cards, count == 10 else { return -1 }

    func countContinuations(_ totalSoFar: CInt) -> CInt {
        var ways: CInt = 0
        for i in 0..<10 {
            guard cards[i] > 0 else { continue }
            let total = totalSoFar + CInt(i + 1)
            if total <= 21 {
                ways += 1                  // Stop after this draw
                if total < 21 {
                    cards[i] -= 1
                    ways += countContinuations(total)
                    cards[i] += 1           // Restore caller's array
                }
            }
        }
        return ways
    }

    return countContinuations(subtotal)
}
