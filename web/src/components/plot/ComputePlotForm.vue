<template>
    <div>
        <v-form>
            <v-container fluid>
                <v-card class="pa-md-10 pa-sm-2 pa-xs-2 mx-auto">
                    <v-row>
                        <v-col
                            class="shrink"
                            xl="6"
                            lg="6"
                            md="6"
                            sm="12"
                            cols="12"
                        >
                            <v-row>
                                <v-col
                                    class="shrink"
                                    xl="6"
                                    lg="6"
                                    md="6"
                                    sm="12"
                                    cols="12"
                                >
                                    <input-renderer
                                        @currentValue="dataFrameInput = $event"
                                        :formInput="getDataFrameInput"
                                    />
                                </v-col>
                                <v-col
                                    class="shrink"
                                    xl="6"
                                    lg="6"
                                    md="6"
                                    sm="12"
                                    cols="12"
                                >
                                    <input-renderer
                                        @currentValue="nameInput = $event"
                                        :formInput="getNameInput"
                                    />
                                </v-col>
                                <v-col
                                    class="shrink"
                                    xl="6"
                                    lg="6"
                                    md="6"
                                    sm="12"
                                    cols="12"
                                >
                                    <input-renderer
                                        @currentValue="typeOfPlotInput = $event"
                                        :formInput="typeOfPlotOptions"
                                    />
                                </v-col>
                            </v-row>
                            <v-row>
                                <v-col
                                    class="shrink"
                                    xl="6"
                                    lg="6"
                                    md="6"
                                    sm="12"
                                    cols="12"
                                    v-for="input in visibleDefaultMetrics"
                                    :key="input.name"
                                >
                                    <input-renderer
                                        @currentValue="formOnChange"
                                        :formInput="input"
                                    />
                                </v-col>
                            </v-row>
                            <v-row v-show="!display_rows()">
                                <v-col
                                    class="shrink"
                                    xl="6"
                                    lg="6"
                                    md="6"
                                    sm="12"
                                    cols="12"
                                    v-for="input in visibleOtherMetrics"
                                    :key="input.name"
                                >
                                    <input-renderer
                                        @currentValue="formOnChange"
                                        :formInput="input"
                                    />
                                </v-col>
                            </v-row>
                            <v-row>
                                <v-col
                                    class="shrink"
                                    xl="6"
                                    lg="6"
                                    md="6"
                                    sm="12"
                                    cols="12"
                                    v-for="input in duplicateResvolers"
                                    :key="input.name"
                                >
                                    <input-renderer
                                        @currentValue="formOnChange"
                                        :formInput="input"
                                    />
                                </v-col>
                            </v-row>
                            <v-col
                                class="shrink"
                                xl="6"
                                lg="6"
                                md="6"
                                sm="12"
                                cols="12"
                                v-for="(input, index) in mockRemainderParameters()"
                                :key="index"
                            >
                                <div>
                                    {{ input }}
                                </div>
                                <input-renderer
                                    @currentValue="formOnChange"
                                    :formInput="input"
                                />
                            </v-col>
                        </v-col>
                        <v-divider vertical></v-divider>
                        <v-col
                            class="shrink"
                            xl="6"
                            lg="6"
                            md="6"
                            sm="12"
                            cols="12"
                        >
                            <v-row v-show="display_rows()">
                                <v-col
                                    class="shrink"
                                    xl="6"
                                    lg="6"
                                    md="6"
                                    sm="12"
                                    cols="12"
                                    v-for="input in visibleOtherMetrics"
                                    :key="input.name"
                                >
                                    <input-renderer
                                        @currentValue="formOnChange"
                                        :formInput="input"
                                    />
                                </v-col>
                            </v-row>
                        </v-col>
                    </v-row>
                    <v-row>
                        <v-col>
                            <v-btn color="accent" @click="compute"
                                >Compute</v-btn
                            >
                        </v-col>
                    </v-row>
                </v-card>
            </v-container>
        </v-form>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import * as FormInput from "../../data/FormInput";
import * as form from "./form";
import InputRenderer from "./InputRenderer.vue";
import * as api from "../../data/api";
import { PlotType } from "../../data/PlotType";
import { DataFrameEntry, DataFrameRow } from "../../data/Plot";

/**
 * Main component of the plots' form for the users input in Web UI.
 */
@Component({
    name: "ComputePlotForm",
    components: {
        InputRenderer,
    },
})
export default class ComputePlotForm extends Vue {
    /**
     * Available data for plot and input form rendering.
     */
    @Prop()
    dataFrame!: api.DataFrame;

    /**
     * All assigned names of the plots.
     */
    @Prop()
    plotNames!: string[];

    private selectedFormInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
    };
    private typeOfPlotInput: FormInput.IFormInput =
        FormInput.generateAutocomplete(
            "Type of Plot",
            Object.values(PlotType),
            true,
            true
        );
    private nameInput: FormInput.IFormInput = FormInput.generateTextField(
        "Name of Plot",
        true,
        true
    );

    private dataFrameInput: FormInput.IFormInput =
        FormInput.generateAutocomplete("DataFrame", ["1"], true, true);

    private duplicateRevolers: string[] = ["Remainder config", "Average"]

    mockRemainderParameters(): {
        [name: string]: Set<string | number | boolean | string[] | number[] | boolean[]>
        } {
        const mockSet1: Set<string | number | boolean | string[] | number[] | boolean[]> = new Set();
        mockSet1.add("1");
        mockSet1.add("2");
        const mockSet2: Set<string | number | boolean | string[] | number[] | boolean[]> = new Set();
        mockSet1.add("3");
        mockSet1.add("4");
        const mockSet3: Set<string | number | boolean | string[] | number[] | boolean[]> = new Set();
        mockSet1.add("1");
        mockSet1.add("2");
        mockSet1.add("3");

        return {
            "a": mockSet1,
            "b": mockSet2,
            "c": mockSet3,
        };
    }

    /**
     * Specifies if rows are displayed.
     */
    display_rows(): boolean {
        switch (this.$vuetify.breakpoint.name) {
            case 'cols': return false
            case 'sm': return false
            default: return true
        }
    }

    /**
     * Calculates all options for specific remainder configs.
     * Collects all possible metric values.
     * @param keyColumns 
     * @param metricColumns 
     * @param remainderConfig 
     * @returns 
     */
    calculateRemainderOptions(
        dataFrame: api.DataFrame,
        keyColumns: string[],
        metricColumns: string[],
        remainderConfig: DataFrameEntry[],
    ): {
        [name: string]: Set<string | number | boolean | string[] | number[] | boolean[]>
        } {
        //dataFrame = this.filter_for_remainder_config(dataFrame, keyColumns, metricColumns, remainderConfig);

        let resulting_input_renderer_values: {
        [name: string]: Set<string | number | boolean | string[] | number[] | boolean[]>
        } = [];

        for (const keyColumn in keyColumns) {
            resulting_input_renderer_values[keyColumn] = [];
        }

        for (const entry of dataFrame.data) {
            for (const keyColumn in keyColumns) {
                resulting_input_renderer_values[keyColumn].add(entry[keyColumn])
            }            
        }

        return resulting_input_renderer_values;
    }

    /**
     * Get the data for plot computation out of the form, only if
     * all required inputs are filled out.
     */
    compute(): void {
        if (this.isFormComplete()) {
            this.$emit("compute", this.getFormData());
        }
    }

    /**
     * Getter for the available form inputs and controls.
     *
     * @returns the default list and the list of other metrics
     *          with the form inputs available for the current
     *          selected type of plot
     */
    get formInputs(): {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } {
        return this.selectedFormInputs;
    }

    /**
     * Getter for the available types of plots.
     *
     * @returns the IFormInput with type of plot
     */
    get typeOfPlotOptions(): FormInput.IFormInput {
        return this.typeOfPlotInput;
    }

    /**
     * Getter for the name input text field.
     *
     * @returns the IFormInput for the name input
     */
    get getNameInput(): FormInput.IFormInput {
        return this.nameInput;
    }

    /**
     * Getter for the data frame input.
     *
     * @returns the IFormInput for the data frame input
     */
    get getDataFrameInput(): FormInput.IFormInput {
        return this.dataFrameInput;
    }

    /**
     * Getter for the visible form inputs in other metrics.
     */
    get visibleOtherMetrics(): FormInput.IFormInput[] {
        return this.formInputs.otherMetrics.filter(
            (input) => input.visible == true
        );
    }

    /**
     * Getter for the visible form inputs in other metrics.
     */
    get visibleDefaultMetrics(): FormInput.IFormInput[] {
        return this.formInputs.default.filter((input) => input.visible == true);
    }

    /**
     * Checks if the form is complete.
     */
    isFormComplete(): boolean {
        let complete = true;

        for (let key of this.getFormData().keys()) {
            if (
                this.getFormData().get(key) == undefined ||
                this.getFormData().get(key) == ""
            ) {
                complete = false;
            }
        }

        return complete;
    }

    /**
     * Checks if the plot name already exists.
     *
     * @returns the name unchanged if it doesn't exist, adds "_counter" to the name otherwise
     */
    plotNameAlreadyExists(): string {
        const nameInput: string = this.getNameInput.model
            .toString()
            .replace(/\s/g, "");

        let counter = 0;
        for (let name of this.plotNames) {
            let suffixLength = counter.toString().length + 1;
            if (name == nameInput) {
                counter++;
            } else if (name.slice(0, -suffixLength) == nameInput) {
                counter++;
            }
        }
        return this.plotNames.includes(nameInput)
            ? nameInput + "_" + counter
            : nameInput;
    }

    /**
     * Getter for the filled in data in the form.
     *
     * @returns a map of all filled in data in the form
     */
    getFormData(): Map<
        string,
        string | number | boolean | string[] | number[] | boolean[]
    > {
        const formData: Map<
            string,
            string | number | boolean | string[] | number[] | boolean[]
        > = new Map();

        formData.set(this.getDataFrameInput.name, this.getDataFrameInput.model);
        formData.set(this.getNameInput.name, this.plotNameAlreadyExists());
        formData.set(this.typeOfPlotOptions.name, this.typeOfPlotOptions.model);

        for (const data of this.formInputs.default) {
            if (data.visible) {
                formData.set(data.name, data.model);
            }
        }

        for (const data of this.formInputs.otherMetrics) {
            if (data.visible) {
                formData.set(data.name, data.model);
            }
        }

        return formData;
    }

    /**
     * Adjust the form if the values change.
     *
     * @param input which value has changed
     */
    formOnChange(input: FormInput.IFormInput): void {
        if (input.parent) {
            FormInput.changeChildVisibility(input, this.formInputs);
        }
    }

    /**
     * Changes the displayed form, depending on the selected type of plot.
     */
    @Watch("typeOfPlotOptions.model")
    selectFormType(): void {
        if (this.typeOfPlotOptions.model == PlotType.LINE_CHART) {
            this.selectedFormInputs = form.getLineChartInputs(this.dataFrame);
        } else if (this.typeOfPlotOptions.model == PlotType.BAR_CHART) {
            this.selectedFormInputs = form.getBarChart(this.dataFrame);
        } else if (this.typeOfPlotOptions.model == PlotType.SCATTER_PLOT) {
            this.selectedFormInputs = form.getScatterPlot(this.dataFrame);
        } else if (this.typeOfPlotOptions.model == PlotType.HEAT_MAP) {
            this.selectedFormInputs = form.getHeatMap(this.dataFrame);
        } else if (this.typeOfPlotOptions.model == PlotType.CONFUSION_MATRIX) {
            this.selectedFormInputs = form.getConfusionMatrix(this.dataFrame);
        } else {
            this.selectedFormInputs = {
                default: [],
                otherMetrics: [],
            };
        }
    }
}
</script>