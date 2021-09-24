<template>
  <div>
    <v-form>
      <v-container fluid>
        <v-card v-bind:class="[!isInSidebar ? 'pa-md-10' : 'pa-md-2']">
          <v-row>
            <v-col>
              <v-row v-show="!isInSidebar">
                <v-col>
                  <input-renderer
                    @currentValue="input = $event"
                    :formInput="executionsInput"
                  />
                </v-col>
                <v-col>
                  <input-renderer
                    @currentValue="dataFrameInput = $event"
                    :formInput="getDataFrameInput"
                  />
                </v-col>
                <v-col>
                  <input-renderer
                    @currentValue="nameInput = $event"
                    :formInput="getNameInput"
                  />
                </v-col>
                <v-col>
                  <input-renderer
                    @currentValue="typeOfPlotInput = $event"
                    :formInput="typeOfPlotOptions"
                  />
                </v-col>
              </v-row>
              <v-row v-show="isInSidebar">
                <v-col>
                  <input-renderer
                    @currentValue="input = $event"
                    :formInput="executionsInput"
                  />
                </v-col>
              </v-row>
              <v-row v-show="isInSidebar">
                <v-col>
                  <input-renderer
                    @currentValue="dataFrameInput = $event"
                    :formInput="getDataFrameInput"
                  />
                </v-col>
              </v-row>
              <v-row v-show="isInSidebar">
                <v-col>
                  <input-renderer
                    @currentValue="nameInput = $event"
                    :formInput="getNameInput"
                  />
                </v-col>
              </v-row>
              <v-row v-show="isInSidebar">
                <v-col>
                  <input-renderer
                    @currentValue="typeOfPlotInput = $event"
                    :formInput="typeOfPlotOptions"
                  />
                </v-col>
              </v-row>
              <v-row>
                <v-col v-for="input in visibleDefaultMetrics" :key="input.name">
                  <input-renderer
                    @currentValue="formOnChange"
                    :formInput="input"
                  />
                </v-col>
              </v-row>
              <v-row>
                <v-col v-for="input in visibleOtherMetrics" :key="input.name">
                  <input-renderer
                    @currentValue="formOnChange"
                    :formInput="input"
                  />
                </v-col>
              </v-row>
              <div>
                <v-alert type="info" v-if="!remainderConfigInputAccepted()">
                  Duplicate values have to be resolved before plot creation.
                </v-alert>
                <v-alert type="success" v-if="remainderConfigInputAccepted()">
                  Duplicate values have been resolved properly.
                </v-alert>
                <v-row>
                  <v-col>
                    <input-renderer
                      @currentValue="formOnChangeDuplicateResolver"
                      :formInput="duplicateResolvers"
                    />
                  </v-col>
                </v-row>
                <v-row v-if="duplicateResolvers.model === 'Remainder config'">
                  <v-col
                    v-for="(input, index) in remainderOptions"
                    :key="index"
                  >
                    <input-renderer
                      @currentValue="formOnChangeRemainderConfigValue"
                      :formInput="input"
                    />
                  </v-col>
                </v-row>
              </div>
            </v-col>
          </v-row>
          <v-row>
            <v-col>
              <v-btn color="accent" @click="compute">Compute</v-btn>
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
import { getDataframeById, getAllPipelineExecutions } from "../../api";
import { PlotType } from "../../data/PlotType";
import { DataFrameEntry, DataFrameRow, filter_for_remainder_config, toCases } from "../../data/Plot";
import { getSimpleExampleDataFrame, getExampleDataFrame } from "../../data/ExampleDataFrames";

export class DuplicateValueResolverResult {
  type: string;
  result: any;

  constructor(type = "", result = undefined){
    this.type = type
    this.result = result
  }
}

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
     * All assigned names of the plots.
     */
    @Prop()
    plotNames!: string[];

    /**
     * Flag to specify if component is used in sidebar.
     */
    @Prop()
    isInSidebar!: boolean;

    private dataFrame: api.DataFrame = getSimpleExampleDataFrame();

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

    private executions: api.PipelineExecutionStatus[] | null = null;

    async mounted(): Promise<void> {
      let executions = (await getAllPipelineExecutions())
      if (executions != undefined){
        executions.filter(
          (execution) => {
            if (execution.executionStatus != undefined){
              return execution.executionStatus == "Success"
            }
            else {
              return false;
            }
          }
        );
        this.executions = executions;

        this.executionsInput = FormInput.generateAutocomplete("Execution ID", this.executions.map((execution) => {
          if (execution.id != undefined){
            return execution.id;
          }
        }), true, true);
      }
    }

    /*private executions: api.PipelineExecutionStatus[] = [
      {
        id: "1",
        executionStatus: "Success",
        dataFrameID: "1",
        metaPipelineID: "1"
      }
    ];*/

    private executionsInput: FormInput.IFormInput | null = null;

    private dataFrameInput: FormInput.IFormInput =
        FormInput.generateAutocomplete("DataFrame", ["1"], true, true);

    private duplicateResolvers: FormInput.IFormInput =
        FormInput.generateAutocomplete("Available duplicate resolvers", ["Remainder config", "Average"], true, true);

    private remainderOptions: FormInput.IFormInput[] | null = null;

    mockRemainderParameters():
        FormInput.IFormInput[] {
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

        const mockList1 = Array.from(mockSet1);
        const mockList2 = Array.from(mockSet1);
        const mockList3 = Array.from(mockSet1);

        let mockRemainderParameters: FormInput.IFormInput[] = []
        mockRemainderParameters.push(FormInput.generateAutocomplete(
            "a", mockList1, true, true
        ))
        mockRemainderParameters.push(FormInput.generateAutocomplete(
            "b", mockList2, true, true
        ))
        mockRemainderParameters.push(FormInput.generateAutocomplete(
            "c", mockList3, true, true
        ))

        return mockRemainderParameters;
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
        currentValues: string[],
        dataFrame: api.DataFrame,
        keyColumns: string[],
        metricColumns: string[],
        remainderConfig: DataFrameEntry[],
    ): FormInput.IFormInput[] {
        dataFrame = filter_for_remainder_config(dataFrame, keyColumns, metricColumns, remainderConfig);

        let resultingInputRendererValues: {
        [name: string]: (Set<string | number | boolean | string[] | number[] | boolean[]>)
        } = [];

        let columnsWithoutKeyColumns: string[] = []

        for (const key in dataFrame.data[0]) {
          if (!keyColumns.includes(key) && !metricColumns.includes(key)) {
            columnsWithoutKeyColumns.push(key)
          }
        }

        for (const column of columnsWithoutKeyColumns) {
            resultingInputRendererValues[column] = new Set();
        }

        let dataFrameCaseData: Map<string, DataFrameRow[]> = toCases(dataFrame, keyColumns)
        dataFrameCaseData = new Map(
          [...dataFrameCaseData]
          .filter(([key, value]) => value.length > 1)
        );

        for (const [key, value] of dataFrameCaseData) {
          for (const keyColumn of keyColumns){
            let columnValue = value[0].entries[keyColumn].value
            let column = keyColumn
          }
        }

        dataFrame.data = dataFrame.data.filter(data => {
          let anyCaseMatches = false;
          for (const [key, value] of dataFrameCaseData) {
            let allValuesMatch = true;
            for (const keyColumn of keyColumns){
              let columnValue = value[0].entries[keyColumn].value
              if(data[keyColumn] != columnValue){
                allValuesMatch = false;
              }
            }
            anyCaseMatches = anyCaseMatches || allValuesMatch;
          }
          return anyCaseMatches;
        });

        console.log(dataFrame)

        for (const entry of dataFrame.data) {
            for (const column of columnsWithoutKeyColumns) {
                resultingInputRendererValues[column].add(entry[column])
            }
        }

        return this.convertInputRendererValuesToFormInput(
          currentValues,
          resultingInputRendererValues);
    }

    /**
     * Converts input renderer values to a IFormInput.
     * @params inputRendererValues
     * @returns
     */
    convertInputRendererValuesToFormInput(
        currentValues: string[],
        inputRendererValues: {
        [name: string]: Set<string | number | boolean | string[] | number[] | boolean[]>
        }
        ): FormInput.IFormInput[] {
        let remainderParameters: FormInput.IFormInput[] = []
        for (const inputRendererValue in inputRendererValues) {
            const inputRendererValueList = Array.from(inputRendererValues[inputRendererValue])
            remainderParameters.push(
                FormInput.generateAutocomplete(
                    inputRendererValue, inputRendererValueList, true, true
                )
            )
        }

        let i = 0;
        for (const value of currentValues) {
          const currentRemainderParameter = remainderParameters[i];
          if (currentRemainderParameter != undefined){
            if (currentRemainderParameter.items != undefined){
              if (value != undefined){
                currentRemainderParameter.items.push(value);
              }
            }            
            currentRemainderParameter.model = value; 
          }
          i++;
        }

        return remainderParameters;
    }

    calculateCurrentRemainderOptions(): void {
        let keyColumns: string[] = []
        let metricColumns: string[] = []

        for (const data of this.formInputs.default) {
            if (data.visible) {
                keyColumns.push(data.model as any);
            }
        }
        for (const data of this.formInputs.otherMetrics) {
            if (data.visible) {
                metricColumns.push(data.model as any);
            }
        }

        let remainderConfig: DataFrameEntry[] = []
        if (this.remainderOptions != undefined){
          for (const data of this.remainderOptions) {
            if (data.model !== "" && data.model != undefined) {
                remainderConfig.push(
                    {
                        column:data.name,
                        value:data.model
                    }
                );
            }
          }
        }

        let currentValues: string[] = []

        if (this.remainderOptions != undefined) {
          currentValues = this.remainderOptions.map((input) => input.model as any);
        }

        const remainderOptions: FormInput.IFormInput[] = this.calculateRemainderOptions(
            currentValues,
            this.dataFrame,
            keyColumns,
            metricColumns,
            remainderConfig,
        )

        this.remainderOptions = remainderOptions
    }

    duplicateValueResolverIsNeeded(): boolean {
        this.calculateCurrentRemainderOptions()
        if (this.remainderOptions != undefined){
          return this.remainderOptions.length > 0;
        }
        else {
          return true;
        }
    }

    remainderConfigInputAccepted(): boolean {
        let isAccepted = true;
        if (this.remainderOptions != undefined){
          for (const remainderOption of this.remainderOptions){
            if (remainderOption != undefined){
              if(remainderOption.items != undefined){
                if (remainderOption.items.length > 1) {
                  isAccepted = false;
                }
              }
            }
            else{
              isAccepted = false;
            }        
          }
        }
        else{
          isAccepted = false;
        }
        return isAccepted;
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
        string | number | boolean | string[] | number[] | boolean[] | DuplicateValueResolverResult
    > {
        const formData: Map<
            string,
            string | number | boolean | string[] | number[] | boolean[] | DuplicateValueResolverResult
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

        const duplicateValueResult = this.getDuplicateValueResult();
        formData.set("Duplicate value result", duplicateValueResult);

        return formData;
    }

    /**
     * Get user input duplicate resolver values.
     *
     * @returns the duplicate resolver result.
     */
    getDuplicateValueResult(): DuplicateValueResolverResult
    {
      var result: any = undefined
      if (this.duplicateResolvers.model == "Remainder config") {
        if (this.remainderOptions != undefined){
          for (const data of this.remainderOptions) {
            if (data.visible) {
                result.push(data);
            }
          }
        }
      }
      return new DuplicateValueResolverResult(
        this.duplicateResolvers.model as any,
        result,
      );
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
     * Adjust the duplicate form if the values change.
     *
     * @param input which value has changed
     */
    formOnChangeDuplicateResolver(input: FormInput.IFormInput): void {
        //this.formOnChange(input);
        if (input.model == "Remainder config") {
          this.calculateCurrentRemainderOptions();
        }
    }

    /**
     * Adjust the duplicate form if the values change.
     *
     * @param input which value has changed
     */
    formOnChangeRemainderConfigValue(input: FormInput.IFormInput): void {
        //this.formOnChange(input);
        this.calculateCurrentRemainderOptions();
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
