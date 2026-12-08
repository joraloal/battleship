import { io } from "https://cdn.socket.io/4.8.4/socket.io.esm.min.js"

const client = io("http://localhost:8000")
client.connect()

client.on("message", msg => {
    serverMessage.innerText = msg
})

sendButton.onclick = () => {
    let msg = textInput.value
    client.emit("message", msg)
}