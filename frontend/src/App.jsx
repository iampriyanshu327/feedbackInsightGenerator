import { useEffect, useMemo, useState } from 'react'
import axios from 'axios'
import PieChartBox from './components/PieChart.jsx'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export default function App() {
	const [products, setProducts] = useState([])
	const [selected, setSelected] = useState('')
	const [summary, setSummary] = useState(null)
	const [loading, setLoading] = useState(false)

	useEffect(() => {
		axios.get(`${API_BASE}/products`).then(r => {
			setProducts(r.data)
			if (r.data && r.data.length > 0) {
				setSelected(r.data[0])
			}
		})
	}, [])

	useEffect(() => {
		if (!selected) return
		setLoading(true)
		axios.get(`${API_BASE}/feedback/summary/${encodeURIComponent(selected)}`).then(r => {
			setSummary(r.data)
		}).finally(() => setLoading(false))
	}, [selected])

	const pieData = useMemo(() => {
		if (!summary) return []
		return [
			{ name: 'Positive', value: summary.positive, color: '#22c55e' },
			{ name: 'Neutral', value: summary.neutral, color: '#a3a3a3' },
			{ name: 'Negative', value: summary.negative, color: '#ef4444' }
		]
	}, [summary])

	return (
		<div style={{ maxWidth: 920, margin: '40px auto', fontFamily: 'Inter, system-ui, Arial' }}>
			<header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
				<h1 style={{ fontSize: 24, margin: 0 }}>Feedback Dashboard</h1>
				<select value={selected} onChange={e => setSelected(e.target.value)} style={{ padding: '8px 12px', borderRadius: 8 }}>
					{products.map(p => (
						<option key={p} value={p}>{p}</option>
					))}
				</select>
			</header>
			<section style={{ background: '#fff', border: '1px solid #eee', borderRadius: 12, padding: 16 }}>
				{loading && <div>Loading...</div>}
				{!loading && summary && (
					<>
						<PieChartBox data={pieData} />
						<div style={{ marginTop: 12, color: '#666' }}>Total feedback: {summary.total}</div>
					</>
				)}
			</section>
		</div>
	)
}
