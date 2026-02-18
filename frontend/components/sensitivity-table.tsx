import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

interface SensitivityTableProps {
    data: Record<string, Record<string, number>>
    currentPrice: number
}

export function SensitivityTable({ data, currentPrice }: SensitivityTableProps) {
    // Extract WACCs (rows) and Growth Rates (cols)
    const waccs = Object.keys(data).sort()
    if (waccs.length === 0) return null
    const growths = Object.keys(data[waccs[0]]).sort()

    const getColor = (price: number) => {
        const diff = (price - currentPrice) / currentPrice
        if (diff > 0.1) return "bg-green-500/20 text-green-700 dark:text-green-400"
        if (diff < -0.1) return "bg-red-500/20 text-red-700 dark:text-red-400"
        return "bg-gray-100 dark:bg-gray-800"
    }

    return (
        <Card className="col-span-1">
            <CardHeader>
                <CardTitle>Sensitivity Analysis (Implied Share Price)</CardTitle>
            </CardHeader>
            <CardContent>
                <div className="overflow-x-auto">
                    <table className="w-full text-sm text-center border-collapse">
                        <thead>
                            <tr>
                                <th className="p-2 border border-border bg-muted">WACC \ Growth</th>
                                {growths.map((g) => (
                                    <th key={g} className="p-2 border border-border bg-muted font-medium">
                                        {g}
                                    </th>
                                ))}
                            </tr>
                        </thead>
                        <tbody>
                            {waccs.map((w) => (
                                <tr key={w}>
                                    <th className="p-2 border border-border bg-muted font-medium">{w}</th>
                                    {growths.map((g) => {
                                        const price = data[w][g]
                                        return (
                                            <td key={`${w}-${g}`} className={`p-2 border border-border ${getColor(price)}`}>
                                                ${price.toFixed(2)}
                                            </td>
                                        )
                                    })}
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </CardContent>
        </Card>
    )
}
