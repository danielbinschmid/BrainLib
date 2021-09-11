<template>
    <div>
        <compute-plot-form
            @compute="formData = $event"
            :dataFrame="dataFrame"
            :plotNames="allPlotNames"
        />

        <br />

        <v-container fluid>
            <v-row>
                <v-col
                    class="shrink"
                    v-for="(plot, index) in plots"
                    :key="plot.name"
                    xl="3"
                    lg="4"
                    md="6"
                    sm="12"
                    xs="12"
                >
                    <plot-card
                        :isVisible="index < numberOfPlots"
                        :plot="plot"
                        @selectPlot="activePlot = plot"
                        @update:minimized="plot.minimized = $event"
                        @deletePlot="deletePlot"
                    />
                </v-col>
            </v-row>

            <br />
            <br />
            <br />

            <v-row class="text-center d-flex align-center justify-space-around">
                <v-btn color="accent" @click="displayMorePlots"
                    >Display More Plots</v-btn
                >
                <v-btn color="accent" @click="displayLessPlots"
                    >Display Less Plots</v-btn
                >
            </v-row>

            <br />
            <br />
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
import { IPlot } from "../../data/Plot";
import { PlotType } from "../../data/PlotType";
import * as api from "../../data/api";
import ComputePlotForm from "./ComputePlotForm.vue";
import PlotCard from "./PlotCard.vue";
import PlotEditView from "./PlotEditView.vue";
/**
 * Main component of the plots' layout for the Web UI.
 */
@Component({
    name: "PlotsLayout",
    components: {
        ComputePlotForm,
        PlotCard,
        PlotEditView,
    },
})
export default class PlotsLayout extends Vue {
    private plotsData: IPlot[] = [];
    private activePlot: IPlot | null = null;
    private numberOfDisplayedPlots = 6;
    private defaultNumberOfPlots = 6;
    private formData: Map<
        string,
        string | number | boolean | string[] | number[] | boolean[]
    > = new Map();

    /**
     * Available data for plot and input form rendering.
     */
    @Prop()
    dataFrame!: api.DataFrame;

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
        string | number | boolean | string[] | number[] | boolean[]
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
     * Getter of the number of plots, which should be displayed on the Web UI.
     */
    get numberOfPlots(): number {
        return this.numberOfDisplayedPlots;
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

    /**
     * Get the plot type out of the form data.
     *
     * @param formData which contains the type of the plot
     * @returns the PlotType
     */
    getPlotType(
        formData: Map<
            string,
            string | number | boolean | string[] | number[] | boolean[]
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
            string | number | boolean | string[] | number[] | boolean[]
        >
    ): string {
        return (
            String(formData.get("Name of Plot")) ?? "Plot" + this.plots.length
        );
    }

    /**
     * Increase the number of shown plots on the Web UI.
     */
    displayMorePlots(): void {
        this.numberOfDisplayedPlots += this.defaultNumberOfPlots;

        if (this.numberOfPlots > this.plots.length) {
            this.numberOfDisplayedPlots = this.plots.length;
        }
    }

    /**
     * Decrease the number of shown plots on the Web UI.
     */
    displayLessPlots(): void {
        if (this.numberOfPlots % this.defaultNumberOfPlots != 0) {
            this.numberOfDisplayedPlots -=
                this.numberOfPlots % this.defaultNumberOfPlots;
        } else {
            this.numberOfDisplayedPlots -= this.defaultNumberOfPlots;
        }

        if (this.numberOfPlots < this.defaultNumberOfPlots) {
            this.numberOfDisplayedPlots = this.defaultNumberOfPlots;
        }
    }

    /**
     * Add more examples of plots to the Web UI.
     */
    @Watch("formData")
    computePlot(): void {
        console.log("von layout");
        console.log(this.getFormData);
        this.plotsData.push({
            name: this.getPlotName(this.getFormData),
            type: this.getPlotType(this.getFormData),
            minimized: false,
            data: this.getFormData,
        });
        console.log(this.allPlotNames);
        this.numberOfDisplayedPlots = this.plotsData.length;
    }

    /**
     * Deletes the specified plot.
     */
    deletePlot(plot: IPlot): void {
        const arrayPosition = this.plots.indexOf(plot);
        this.plots.splice(arrayPosition, 1);
    }
}
</script>
