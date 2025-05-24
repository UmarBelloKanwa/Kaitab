console.log('Yess')

const str = (d) => JSON.stringify(d)
const action = 'send-otp';
const data = {
    "public_id": "b7504f6f-31bf-4a57-ab00-d8e97ec089b9",
    "contact": "user2@example.com",
    "contact_type": "email"
};
const res = await fetch(`http://localhost:8000/api/py/auth/${action}`, {
    method: 'POST',
    body: str(data)
});

const result = await res.json()

console.log(str(result));