import { PieChart, Pie, Cell, Legend, Tooltip, ResponsiveContainer } from 'recharts'

export default function PieChartBox({ data }) {
	return (
		<div style={{ width: '100%', height: 360 }}>
			<ResponsiveContainer>
				<PieChart>
					<Pie dataKey="value" data={data} cx="50%" cy="50%" outerRadius={120} label>
						{data.map((entry, index) => (
							<Cell key={`cell-${index}`} fill={entry.color} />
						))}
					</Pie>
					<Tooltip />
					<Legend />
				</PieChart>
			</ResponsiveContainer>
		</div>
	)
}
