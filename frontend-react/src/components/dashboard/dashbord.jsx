import { useEffect } from "react"
import axiosInstance from "../../axioxInstance"

const Dashboard = () => {
    useEffect(() => {
       const fetchProtectedData = async () =>{
            try{
                const response = await axiosInstance.get('/users/')
                console.log("success: ", response.data)
            }catch(error){
                console.error("error fetching data", error)
            }
        }
        fetchProtectedData();
}, [])
  return (
    <div className='text-light container'> Dashboard </div>
  )
}

export default Dashboard
