import axios from "axios";
import * as api from "@/data/api";

/**
 * Makes a get request to the api to get a data frame by id
 * 
 * @param id the id of the data frame to get
 * @returns the DataFrame
 */
 export async function getDataFrame(id: number): Promise<api.DataFrame | undefined> {
    if (id) {
        try {
            const response = await axios.get(`/api/data-frames/${id}`);
            return response.data;
        } catch {
            return undefined;
        }
    } else {
        return undefined;
    }
}