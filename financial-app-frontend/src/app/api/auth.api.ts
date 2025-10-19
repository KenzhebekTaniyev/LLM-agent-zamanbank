// import api from "@/app/api/axios"
import init_api from "@/app/api/axios"

const login = async (user: any) => {
    const api = init_api()
    try {
        const res = await api.post("/auth/login", user)
        return res.data
    } catch (err) {
        console.log(err)
    }
}

export {login}
