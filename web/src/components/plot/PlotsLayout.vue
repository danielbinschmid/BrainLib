<template>
    <div>
        <compute-plot-form
            @compute="onCompute"
            :plotNames="allPlotNames"
            :isInSidebar="false"
        />

        <br />

        <v-container fluid>
            <pagination
                title="Plots" 
                :items="plots"
                :orderings="orderings"
                :stringify="stringifyPlot"
                :pageSize.sync="plotsPageSize"
            >
                <template v-slot:default="{ item }">
                    <plot-card
                        :plot="item"
                        @selectPlot="activePlot = item"
                        @update:minimized="item.minimized = $event"
                        @deletePlot="deletePlot"
                    />
                </template>
            </pagination>
        </v-container>

        <plot-edit-view
            :activePlot="activePlot"
            @closePlot="activePlot = null"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import { DuplicateValueResolverResult, IPlot } from "../../data/Plot";
import { PlotType } from "../../data/PlotType";
import * as api from "../../data/api";
import ComputePlotForm from "./ComputePlotForm.vue";
import PlotCard from "./PlotCard.vue";
import PlotEditView from "./PlotEditView.vue";
import Pagination from "../Pagination.vue";
import { getSimpleExampleDataFrame } from "../../data/ExampleDataFrames";

/**
 * Main component of the plots' layout for the Web UI.
 */
@Component({
    name: "PlotsLayout",
    components: {
        ComputePlotForm,
        PlotCard,
        PlotEditView,
        Pagination,
    },
})
export default class PlotsLayout extends Vue {
    private plotsData: IPlot[] = [];
    private activePlot: IPlot | null = null;
    private formData: Map<
        string,
        | string
        | number
        | boolean
        | string[]
        | number[]
        | boolean[]
        | DuplicateValueResolverResult
    > = new Map();
    /**
     * Available data for plot and input form rendering.
     */
    private dataFrame!: api.DataFrame;

    private readonly orderings = [
        {
            name: "Last updated",
            order: (items: IPlot[]) => items,
        },
    ];

    private stringifyPlot(plot: IPlot): string {
        return "empty string";
    }
    /**
     * Getter for the plots' data.
     *
     * @returns the IPlot[] list of plots' data
     */
    get plots(): IPlot[] {
        return this.plotsData;
    }

    /**
     * Getter for the form data.
     *
     * @returns the Map<key, value> with form data,
     *          where key is the name of form input
     *          and value the value of the form input
     */
    get getFormData(): Map<
        string,
        | string
        | number
        | boolean
        | string[]
        | number[]
        | boolean[]
        | DuplicateValueResolverResult
    > {
        return this.formData;
    }

    /**
     * Returns true if there is no plots' data available.
     */
    get isPlotsDataEmpty(): boolean {
        return this.plotsData != null && this.plotsData.length != 0
            ? false
            : true;
    }

    /**
     * Getter for all existing plot names without whitespaces.
     *
     * @returns the list of all plot names without whitespaces
     */
    get allPlotNames(): string[] {
        return this.plots.map((data) => {
            return data.name.replace(/\s/g, "");
        });
    }

    private onCompute(
        formData: Map<
            string,
            | string
            | number
            | boolean
            | string[]
            | number[]
            | boolean[]
            | DuplicateValueResolverResult
        >,
        dataFrame: api.DataFrame
    ): void {
        this.dataFrame = dataFrame;
        this.formData = formData;
    }

    /**
     * Get the plot type out of the form data.
     *
     * @param formData which contains the type of the plot
     * @returns the PlotType
     */
    getPlotType(
        formData: Map<
            string,
            | string
            | number
            | boolean
            | string[]
            | number[]
            | boolean[]
            | DuplicateValueResolverResult
        >
    ): PlotType {
        let plotType: PlotType = PlotType.LINE_CHART;

        if (formData.get("Type of Plot") == PlotType.BAR_CHART) {
            plotType = PlotType.BAR_CHART;
        } else if (formData.get("Type of Plot") == PlotType.SCATTER_PLOT) {
            plotType = PlotType.SCATTER_PLOT;
        } else if (formData.get("Type of Plot") == PlotType.HEAT_MAP) {
            plotType = PlotType.HEAT_MAP;
        } else if (formData.get("Type of Plot") == PlotType.CONFUSION_MATRIX) {
            plotType = PlotType.CONFUSION_MATRIX;
        }

        return plotType;
    }

    /**
     * Get the plot name out of the form data.
     *
     * @param formData which contains the name
     * @returns the name of the plot
     */
    getPlotName(
        formData: Map<
            string,
            | string
            | number
            | boolean
            | string[]
            | number[]
            | boolean[]
            | DuplicateValueResolverResult
        >
    ): string {
        return (
            String(formData.get("Name of Plot")) ?? "Plot" + this.plots.length
        );
    }

    /**
     * Add more examples of plots to the Web UI.
     */
    @Watch("formData")
    computePlot(): void {
        this.plotsData.push({
            name: this.getPlotName(this.getFormData),
            type: this.getPlotType(this.getFormData),
            minimized: false,
            data: this.getFormData,
            dataFrame: this.dataFrame,
        });
    }

    /**
     * Deletes the specified plot.
     */
    deletePlot(plot: IPlot): void {
        const arrayPosition = this.plots.indexOf(plot);
        this.plots.splice(arrayPosition, 1);
    }

    /**
     * Getter for the page size
     */
    private get plotsPageSize(): number {
        return this.$store.state.persist.plotsPageSize;
    }

    /**
     * Setter for the page size
     */
    private set plotsPageSize(value: number) {
        this.$store.commit("setPlotsPageSize", value);
    }
}
</script>
