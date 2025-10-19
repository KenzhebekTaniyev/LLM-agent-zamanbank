// import api from "@/app/api/axios"
import init_api from "@/app/api/axios"

const ask = async (message: string, userId: number) => {
    const api = init_api()
    try {
        const res = await api.post("/chat/ask", {
            message,
        })
        return res.data
    } catch (err) {
        console.log(err)
    }
}

export {ask}
