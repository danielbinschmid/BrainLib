<template>
    <div>
        <v-container fluid>
            <h1>Pipelines</h1>
            <br />
            <pagination :items="pipelines">
                <template v-slot:default="{ item }">
                    <pipeline-card
                        :pipeline="item"
                        @selectPipeline="activePipeline = pipeline"
                        @deletePipeline="deletePipeline"
                    />
                </template>
            </pagination>
        </v-container>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import PipelineCard from "./PipelineCard.vue";
import Pagination from "../Pagination.vue";
import exampleData, { Pipeline } from "@/data/Pipeline";

/**
 * Main component of the pipeline list layout for the Web UI.
 */
@Component({
    name: "PipelinesLayout",
    components: {
        PipelineCard,
        Pagination
    },
})
export default class PipelinesLayout extends Vue {
    //Pipeline variables in general
    private pipelines: Pipeline[] = [];
    private activePipeline: Pipeline | null = null;

    //Add Pipeline variables
    private addPipelineDialog = false;
    private id = "";
    private description = "";
    private idUnique = true;
    private idEmpty = true;
    private errorMessages = "";

    /**
     * Vue: Run code after an instance is created.
     * (Loading the example data into the array before rendering the page.)
     */
    private created(): void {
        this.pipelines = exampleData();
    }

    /**
     * Deletes the specified pipeline.
     */
    private deletePipeline(pipeline: Pipeline): void {
        var pageChangeValue = 0;
        var pageSizeChange = { key: "0", value: 0 };

        /*
        if (
            this.previousPaginationLength < this.paginationLength &&
            this.page == this.paginationLength &&
            this.selectedItem != "All"
        ) {
            pageChangeValue = this.previousPaginationLength;
            pageSizeChange = {
                key: this.pageSize.toString(),
                value: this.pageSize,
            };
        } else {
            pageChangeValue = this.page;
            if (this.selectedItem == "All") {
                pageSizeChange = {
                    key: (this.pipelines.length - 1).toString(),
                    value: this.pipelines.length - 1,
                };
            } else {
                pageSizeChange = {
                    key: this.pageSize.toString(),
                    value: this.pageSize,
                };
            }
        }

        const arrayPosition = this.pipelines.indexOf(pipeline);
        this.pipelines.splice(arrayPosition, 1);

        this.handlePageSizeChange(pageSizeChange);
        this.handlePageChange(pageChangeValue);
        */
    }

    /**
     * Adds a new pipeline to the data.
     */
    private addPipeline(): void {
        var pageChangeValue = 0;
        var pageSizeChange = { key: "0", value: 0 };
        /*
        if (
            this.nextPaginationLength > this.page &&
            this.selectedItem != "All"
        ) {
            pageChangeValue = this.nextPaginationLength;
            pageSizeChange = {
                key: this.pageSize.toString(),
                value: this.pageSize,
            };
        } else {
            pageChangeValue = this.page;

            if (this.selectedItem == "All") {
                pageSizeChange = {
                    key: (this.pipelines.length + 1).toString(),
                    value: this.pipelines.length + 1,
                };
            } else {
                pageSizeChange = {
                    key: this.pageSize.toString(),
                    value: this.pageSize,
                };
            }
        }
        console.log(pageSizeChange.value);

        var trimmedID = this.id.replace(/\s/g, "");
        var trimmedDescription = this.description.trim();

        this.pipelineData.push({
            id: trimmedID,
            description: trimmedDescription,
            status: "New",
            minimized: false,
            columnSize: 4,
        });

        this.numberOfDisplayedPipelines = this.pipelineData.length;

        this.resetForm();

        this.handlePageSizeChange(pageSizeChange);
        this.handlePageChange(pageChangeValue);
        */
    }
}
</script>
