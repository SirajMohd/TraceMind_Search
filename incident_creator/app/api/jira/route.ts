import { NextResponse } from 'next/server';

/**
 * @param {Request} request
 */
export async function POST(request: Request) {
  const body = await request.json();
  const { summary, description, incidentId, clientId } = body;
  const auth = Buffer.from(`${process.env.JIRA_EMAIL}:${process.env.JIRA_API_TOKEN}`).toString('base64');

  try {
    // 1. Create Jira Ticket
    const jiraRes = await fetch(`https://${process.env.JIRA_DOMAIN}/rest/api/3/issue`, {
      method: 'POST',
      headers: {
        'Authorization': `Basic ${auth}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        fields: {
          project: { key: "KAN" },
          summary: summary,
          issuetype: { name: "Task" },
          labels: ["webapp-generated", incidentId], // Unique Identifier
          description: {
            type: "doc", version: 1,
            content: [{ type: "paragraph", content: [{ text: description, type: "text" }] }]
          },
          customfield_10119: clientId
        }
      })
    });

    const ticket = await jiraRes.json();    
    return NextResponse.json({ success: true, ticketKey: ticket.key });
  } catch (err: any) {
    return NextResponse.json({ success: false, error: err.message }, { status: 500 });
  }
}