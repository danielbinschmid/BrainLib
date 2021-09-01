import { PipelineStatus } from "../components/PipelineStatus";

/**
 * Interface with data, current status and column size of the pipeline.
 */
 export interface IPipeline {
    id: string;
    description: string;
    //validationResult: object;
    status: string;
    columnSize: number;
    minimized: boolean;
    //data:...
}

/**
* Add example data to the pipelines array.
*/
export default function addPipelinesExampleData(): IPipeline[] {
    const pipelinesData: IPipeline[] = [];
    pipelinesData.push({
        id: "Pipeline 1",
        description: "Lorem ipsum dolor sit amet, consetetur sadipscing elitr, sed diam nonumy eirmod tempor invidunt ut labore et dolore magna aliquyam erat, sed diam voluptua. At vero eos et accusam et justo duo dolores et ea rebum. Stet clita kasd gubergren, no sea takimata sanctus est Lorem ipsum dolor sit amet.",
        status: PipelineStatus.SUCCESS,
        minimized: false,
        columnSize: 4,
    });
    pipelinesData.push({
        id: "Pipeline 2",
        description: "This is an example description.",
        status: PipelineStatus.FAILED,
        minimized: false,
        columnSize: 4,
    });
    pipelinesData.push({
        id: "Pipeline 3",
        description: "This is an example description.",
        status: PipelineStatus.PAUSED,
        minimized: false,
        columnSize: 4,
    });
    pipelinesData.push({
        id: "Pipeline 4",
        description: "This is an example description.",
        status: PipelineStatus.RUNNING,
        minimized: false,
        columnSize: 4,
    });
    pipelinesData.push({
        id: "Pipeline 5",
        description: "This is an example description.",
        status: PipelineStatus.INITIALIZING,
        minimized: false,
        columnSize: 4,
    });
    pipelinesData.push({
        id: "Pipeline 6",
        description: "This is an example description.",
        status: PipelineStatus.PENDING,
        minimized: false,
        columnSize: 4,
    });
    return pipelinesData;
}
