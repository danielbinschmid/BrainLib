<template>
    <div>
        <v-container fluid>
            <h1>Pipelines</h1>
            <br />
            <v-row class="d-flex align-center">
                <v-col
                    class="shrink"
                    v-for="(pipeline, index) in pipelines"
                    :key="pipeline.id"
                    xl="3"
                    lg="4"
                    md="6"
                    sm="12"
                    xs="12"
                >
                    <pipeline-card
                        :isVisible="
                            index >= pageStartIndex && index <= pageEndIndex
                        "
                        :pipeline="pipeline"
                        @selectPipeline="activePipeline = pipeline"
                        @update:minimized="pipeline.minimized = $event"
                        @deletePipeline="deletePipeline"
                    />
                </v-col>

                <v-col
                    class="shrink justify-center"
                    align="center"
                    xl="3"
                    lg="4"
                    md="6"
                    sm="12"
                    xs="12"
                >
                    <template>
                        <v-row justify="center">
                            <v-dialog
                                v-model="addPipelineDialog"
                                persistent
                                max-width="600px"
                            >
                                <template
                                    v-slot:activator="{ on: dialog, attrs }"
                                >
                                    <v-tooltip top>
                                        <template
                                            v-slot:activator="{
                                                on: tooltip,
                                            }"
                                        >
                                            <v-btn
                                                icon
                                                color="accent"
                                                v-bind="attrs"
                                                v-on="{
                                                    ...tooltip,
                                                    ...dialog,
                                                }"
                                                x-large
                                            >
                                                <v-icon x-large
                                                    >mdi-plus-circle
                                                </v-icon>
                                            </v-btn>
                                        </template>
                                        <span>
                                            {{ "Add New Pipeline" }}
                                        </span>
                                    </v-tooltip>
                                </template>
                                <v-card>
                                    <v-card-title>
                                        <span class="text-h5"
                                            >New Pipeline</span
                                        >
                                    </v-card-title>
                                    <v-card-text>
                                        <v-container>
                                            <v-row>
                                                <v-col cols="12" sm="8" md="6">
                                                    <v-text-field
                                                        v-model="id"
                                                        label="ID*"
                                                        hint="WARNING: Spaces will be deleted from the input."
                                                        persistent-hint
                                                        :rules="[
                                                            () =>
                                                                !!id ||
                                                                'This field is required',
                                                            uniqueIDCheck,
                                                            idCheck,
                                                        ]"
                                                        :error-messages="
                                                            errorMessages
                                                        "
                                                        @input="emptyIDCheck"
                                                        required
                                                    ></v-text-field>
                                                </v-col>
                                                <v-col cols="12">
                                                    <v-text-field
                                                        v-model="description"
                                                        label="Description"
                                                        hint="Can also be added later on."
                                                        clearable
                                                    ></v-text-field>
                                                </v-col>
                                            </v-row>
                                        </v-container>
                                        <small>*indicates required field</small>
                                    </v-card-text>
                                    <v-card-actions>
                                        <v-spacer></v-spacer>
                                        <div
                                            v-if="
                                                !this.idUnique || this.idEmpty
                                            "
                                        >
                                            <v-btn
                                                color="accent"
                                                text
                                                @click="
                                                    addPipelineDialog = false
                                                "
                                                @click.stop="addPipeline"
                                                disabled
                                            >
                                                Create
                                            </v-btn>
                                        </div>
                                        <div
                                            v-if="
                                                this.idUnique && !this.idEmpty
                                            "
                                        >
                                            <v-btn
                                                color="accent"
                                                text
                                                @click="
                                                    addPipelineDialog = false
                                                "
                                                @click.stop="addPipeline"
                                            >
                                                Create
                                            </v-btn>
                                        </div>
                                        <v-btn
                                            color="grey"
                                            text
                                            @click="addPipelineDialog = false"
                                            @click.stop="resetForm"
                                        >
                                            Cancel
                                        </v-btn>
                                    </v-card-actions>
                                </v-card>
                            </v-dialog>
                        </v-row>
                    </template>
                </v-col>
            </v-row>

            <br />
            <br />
            <br />

            <v-row class="text-center d-flex align-center justify-center">
                <v-pagination
                    v-model="page"
                    :length="paginationLength"
                    :total-visible="6"
                    color="accent"
                    @input="handlePageChange"
                ></v-pagination>

                <v-col cols="4" sm="1">
                    <v-select
                        v-model="pageSize"
                        :items="pageSizes"
                        item-text="key"
                        item-value="value"
                        label="Items per Page"
                        color="accent"
                        return-object
                        @change="handlePageSizeChange"
                        @input="selectionKey"
                    ></v-select>
                </v-col>
            </v-row>
        </v-container>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
//import { Prop } from "vue-property-decorator";
import Component from "vue-class-component";
import PipelineCard from "../components/PipelineCard.vue";
import exampleData, { IPipeline } from "../data/Pipeline";
import { IPageSizes } from "../data/PageSizes";
import axios from "axios";
import * as api from "../data/api";
import {
    deleteMetaPipeline,
    getMetaPipeline,
    getMetaPipelines,
    addMetaPipeline,
} from "../api";

/**
 * Main component of the pipeline list layout for the Web UI.
 */
@Component({
    name: "PipelinesLayout",
    components: {
        PipelineCard,
    },
})
export default class PipelinesLayout extends Vue {
    //Pipeline variables in general
    private pipelineData: IPipeline[] = [];
    private metaPipelineData: api.MetaPipelineSummary[] | undefined; ///////////////
    private activePipeline: IPipeline | null = null;

    //Add Pipeline variables
    private addPipelineDialog = false;
    private id = "";
    private description = "";
    private idUnique = true;
    private idEmpty = true;
    private errorMessages = "";

    //Pagination variables
    private page = 1;
    private pageSize = 5;
    private selectedItem = "";

    /**
     * Vue: Run code after an instance is created.
     * (Loading the example data into the array before rendering the page.)
     */
    private async created(): Promise<void> {
        this.pipelineData = exampleData();
        //this.metaPipelineData = await getMetaPipelines(); //////////////////////
    }

    private get metaPipelines(): api.MetaPipelineSummary[] {
        ///////////////////
        const metaPipelineSummaries = this.metaPipelineData;
        if (metaPipelineSummaries != undefined) {
            return metaPipelineSummaries;
        } else {
            return [];
        }
    }

    /**
     * Getter for the pipelines' data.
     */
    private get pipelines(): IPipeline[] {
        return this.pipelineData;
    }

    private deleteMetaPipeline(metaPipeline: api.MetaPipelineSummary): void {
        //////////////////////////
        var pageChangeValue = 0;
        var pageSizeChange = { key: "0", value: 0 };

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
                    key: (this.metaPipelines.length - 1).toString(),
                    value: this.metaPipelines.length - 1,
                };
            } else {
                pageSizeChange = {
                    key: this.pageSize.toString(),
                    value: this.pageSize,
                };
            }
        }

        const arrayPosition = this.metaPipelines.indexOf(metaPipeline);
        this.metaPipelines.splice(arrayPosition, 1);

        this.handlePageSizeChange(pageSizeChange);
        this.handlePageChange(pageChangeValue);
    }

    /**
     * Deletes the specified pipeline.
     */
    private deletePipeline(pipeline: IPipeline): void {
        var pageChangeValue = 0;
        var pageSizeChange = { key: "0", value: 0 };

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
    }

    private addMetaPipeline(): void {
        ///////////////////////////////////
        var pageChangeValue = 0;
        var pageSizeChange = { key: "0", value: 0 };

        var trimmedID = this.id.replace(/\s/g, "");
        var trimmedDescription = this.description.trim();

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
                    key: (this.metaPipelines.length + 1).toString(),
                    value: this.metaPipelines.length + 1,
                };
            } else {
                pageSizeChange = {
                    key: this.pageSize.toString(),
                    value: this.pageSize,
                };
            }
        }

        if (this.metaPipelineData != undefined) {
            this.metaPipelineData.push({
                id: trimmedID,
                description: trimmedDescription,
                validationResult: { validationResult: true },
                minimized: false,
                columnSize: 4,
            });
        }

        this.resetForm();

        this.handlePageSizeChange(pageSizeChange);
        this.handlePageChange(pageChangeValue);
    }

    /**
     * Adds a new pipeline to the data.
     */
    private addPipeline(): void {
        var pageChangeValue = 0;
        var pageSizeChange = { key: "0", value: 0 };

        var trimmedID = this.id.replace(/\s/g, "");
        var trimmedDescription = this.description.trim();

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

        this.pipelineData.push({
            id: trimmedID,
            description: trimmedDescription,
            status: "New",
            minimized: false,
            columnSize: 4,
        });

        this.resetForm();

        this.handlePageSizeChange(pageSizeChange);
        this.handlePageChange(pageChangeValue);
    }

    private uniqueIDCheck2(): boolean { /////////////////////////////////////////////////
        var trimmedID = this.id.replace(/\s/g, "");
        this.idUnique = true;

        if (this.metaPipelineData != undefined) {
        this.metaPipelineData.forEach((metaPipeline) => {
                var trimmedExistingID = metaPipeline.id.replace(/\s/g, "");
                if (trimmedExistingID === trimmedID) {
                    this.idUnique = false;
                }
            });
        }

        if (!this.idUnique) {
            return false;
        }

        return true;
    }

    /**
     * Checks whether the specified pipeline id is already taken.
     */
    private uniqueIDCheck(): boolean {
        var trimmedID = this.id.replace(/\s/g, "");
        this.idUnique = true;

        this.pipelineData.forEach((pipeline) => {
            var trimmedExistingID = pipeline.id.replace(/\s/g, "");
            if (trimmedExistingID === trimmedID) {
                this.idUnique = false;
            }
        });

        if (!this.idUnique) {
            return false;
        }

        return true;
    }

    /**
     * Sets the error message to "ID must be unique." when there is input on the id field and this input is already taken (= not unique).
     */
    private idCheck(): boolean {
        this.errorMessages =
            this.id && !this.idUnique ? "ID must be unique." : "";
        return true;
    }

    /**
     * Checks whether the id input field is empty.
     */
    private emptyIDCheck(): boolean {
        var trimmedID = this.id.replace(/\s/g, "");

        if (trimmedID != "") {
            this.idEmpty = false;
        } else {
            this.idEmpty = true;
        }
        if (!this.idEmpty) {
            return false;
        }

        return true;
    }

    /**
     * Resets the add pipeline form.
     */
    private resetForm(): void {
        this.id = "";
        this.description = "";
        this.idEmpty = true;
    }

    /**
     * Getter for the displayed pages of the pipelines with one pipeline less.
     */
    private get previousPaginationLength(): number {
        return Math.max(
            1,
            Math.ceil((this.pipelines.length - 1) / Math.max(1, this.pageSize))
        );
    }

    /**
     * Getter for the displayed pages of the pipelines.
     */
    private get paginationLength(): number {
        return Math.max(
            1,
            Math.ceil(this.pipelines.length / Math.max(1, this.pageSize))
        );
    }

    /**
     * Getter for the displayed pages of the pipelines with one pipeline more.
     */
    private get nextPaginationLength(): number {
        return Math.max(
            1,
            Math.ceil((this.pipelines.length + 1) / Math.max(1, this.pageSize))
        );
    }

    private get pageSizes2(): IPageSizes[] { /////////////////////////////
        var pageSizes = [
            { key: "5", value: 5 },
            { key: "10", value: 10 },
            { key: "15", value: 15 },
            { key: "20", value: 20 },
            { key: "25", value: 25 },
            { key: "All", value: this.metaPipelines.length },
        ];
        return pageSizes;
    }

    /**
     * Getter for the possible visible pipelines per page.
     */
    private get pageSizes(): IPageSizes[] {
        var pageSizes = [
            { key: "5", value: 5 },
            { key: "10", value: 10 },
            { key: "15", value: 15 },
            { key: "20", value: 20 },
            { key: "25", value: 25 },
            { key: "All", value: this.pipelines.length },
        ];
        return pageSizes;
    }

    /**
     * Getter to get the first pipeline displayed on this page.
     */
    private get pageStartIndex(): number {
        return (this.page - 1) * this.pageSize;
    }

    /**
     * Getter to get the last pipeline displayed on this page.
     */
    private get pageEndIndex(): number {
        return (this.page - 1) * this.pageSize + this.pageSize - 1;
    }

    /**
     * If the amount of pipelines per page is changed, the page size needs to be adapted.
     */
    private handlePageSizeChange(size: IPageSizes): void {
        this.page = 1;
        this.pageSize = size.value;
    }

    /**
     * If the user changes the page different pipelines need to be displayed.
     */
    private handlePageChange(value: number): void {
        this.page = value;
    }

    /**
     * Sets selectedItem to the key of the item which is selected in the selector which defines the amount of visible pipelines on each page.
     */
    private selectionKey(item: IPageSizes): void {
        this.selectedItem = item.key;
    }
}
</script>
