// src/app/api/waitlist/route.ts
import { NextRequest, NextResponse } from 'next/server'
import { getWaitlistCount, addToWaitlist } from '@/lib/db'

// GET /api/waitlist - returns current count
export async function GET() {
  try {
    const count = getWaitlistCount()
    return NextResponse.json({ count })
  } catch {
    return NextResponse.json({ count: 0 })
  }
}

// POST /api/waitlist - register new email
export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    const { email, name, phone, source = 'landing' } = body

    if (!email || !name) {
      return NextResponse.json(
        { success: false, error: 'Email and name are required' },
        { status: 400 }
      )
    }

    const result = addToWaitlist(email, name, phone)
    return NextResponse.json(result)
  } catch {
    return NextResponse.json(
      { success: false, error: 'Invalid request' },
      { status: 400 }
    )
  }
}

// Client usage:
//
// async function joinWaitlist(email: string, name: string, phone?: string) {
//   const res = await fetch('/api/waitlist', {
//     method: 'POST',
//     headers: { 'Content-Type': 'application/json' },
//     body: JSON.stringify({ email, name, phone }),
//   })
//   return res.json()
// }
//
// async function getWaitlistCount() {
//   const res = await fetch('/api/waitlist')
//   return res.json()
// }