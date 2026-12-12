import { useEffect, useState } from 'react'
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts'
import './App.css'

type Person = { id: number; name: string }
type Weight = { id: number; person_id: number; recorded_on: string; kg: number }
type Food = { id: number; person_id: number; recorded_on: string; description: string }
const api = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/backend'

async function request(path: string, options?: RequestInit) {
  const response = await fetch(api + path, options)
  if (!response.ok) throw new Error('요청에 실패했습니다. 입력 내용과 서버 상태를 확인하세요.')
  if (response.status === 204) return null
  return response.json()
}

function App() {
  const [person, setPerson] = useState<Person | null>(null)
  const [name, setName] = useState('')
  const [weights, setWeights] = useState<Weight[]>([])
  const [foods, setFoods] = useState<Food[]>([])
  const [day, setDay] = useState('')
  const [value, setValue] = useState('')
  const [editing, setEditing] = useState<number | null>(null)
  const [error, setError] = useState('')
  const [page, setPage] = useState(window.location.pathname === '/frontend/food' ? 'food' : 'weight')

  useEffect(() => {
    function syncPage() { setPage(window.location.pathname === '/frontend/food' ? 'food' : 'weight'); setEditing(null); setValue('') }
    window.addEventListener('popstate', syncPage)
    return () => window.removeEventListener('popstate', syncPage)
  }, [])

  function navigate(next: string) {
    window.history.pushState(null, '', `/frontend/${next}`)
    setPage(next); setEditing(null); setValue('')
  }

  async function loadRecords(id: number) {
    const [weightList, foodList] = await Promise.all([
      request(`/weight?person_id=${id}`), request(`/food?person_id=${id}`),
    ])
    setWeights(weightList)
    setFoods(foodList)
  }

  async function saveName(event: React.FormEvent) {
    event.preventDefault()
    setError('')
    try {
      const saved = await request('/person', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name }),
      })
      await loadRecords(saved.id)
      setPerson(saved)
    } catch (e) { setError((e as Error).message) }
  }

  async function saveRecord(event: React.FormEvent) {
    event.preventDefault()
    if (!person) return
    setError('')
    const data = page === 'weight'
      ? { person_id: person.id, recorded_on: day, kg: Number(value) }
      : { person_id: person.id, recorded_on: day, description: value }
    try {
      await request(`/${page}${editing === null ? '' : `/${editing}`}`, {
        method: editing === null ? 'POST' : 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data),
      })
      setValue(''); setEditing(null)
      await loadRecords(person.id)
    } catch (e) { setError((e as Error).message) }
  }

  async function removeRecord(id: number) {
    if (!person) return
    try {
      await request(`/${page}/${id}`, { method: 'DELETE' })
      setEditing(null); setValue('')
      await loadRecords(person.id)
    } catch (e) { setError((e as Error).message) }
  }

  function editRecord(record: Weight | Food) {
    setEditing(record.id); setDay(record.recorded_on)
    setValue('kg' in record ? String(record.kg) : record.description)
  }

  return <main>
    <h1>healthy-day</h1>
    <p>로컬 실습용입니다. 이름은 로그인이 아닙니다.</p>
    {error && <p role="alert">{error}</p>}
    {!person ? <form onSubmit={saveName}>
      <label>이름 <input value={name} onChange={e => setName(e.target.value)} required maxLength={50} /></label>
      <button>시작</button>
    </form> : <>
      <p>{person.name} 님의 기록 <button onClick={() => setPerson(null)}>이름 변경</button></p>
      <nav><a href="/frontend/weight" onClick={e => { e.preventDefault(); navigate('weight') }}>몸무게</a> | <a href="/frontend/food" onClick={e => { e.preventDefault(); navigate('food') }}>음식</a></nav>
      <h2>{page === 'weight' ? '몸무게' : '음식'} 기록</h2>
      <form onSubmit={saveRecord}>
        <label>날짜 <input type="date" value={day} onChange={e => setDay(e.target.value)} required /></label>{' '}
        <label>{page === 'weight' ? '몸무게(kg)' : '음식'} <input type={page === 'weight' ? 'number' : 'text'} min={page === 'weight' ? '0.1' : undefined} max={page === 'weight' ? '500' : undefined} step={page === 'weight' ? '0.1' : undefined} maxLength={page === 'food' ? 200 : undefined} value={value} onChange={e => setValue(e.target.value)} required /></label>{' '}
        <button>{editing === null ? '등록' : '수정 저장'}</button>
        {editing !== null && <button type="button" onClick={() => { setEditing(null); setValue('') }}>취소</button>}
      </form>
      <ul>{(page === 'weight' ? weights : foods).map(record => <li key={record.id}>
        {record.recorded_on} — {'kg' in record ? `${record.kg} kg` : record.description}{' '}
        <button onClick={() => editRecord(record)}>수정</button>{' '}
        <button onClick={() => removeRecord(record.id)}>삭제</button>
      </li>)}</ul>
      {page === 'weight' && weights.length > 0 && <><h3>몸무게 변화</h3><LineChart width={600} height={300} data={weights} margin={{ right: 25 }}><CartesianGrid /><XAxis dataKey="recorded_on" /><YAxis domain={['auto', 'auto']} /><Tooltip /><Line dataKey="kg" name="몸무게(kg)" stroke="#2563eb" /></LineChart></>}
    </>}
  </main>
}

export default App
